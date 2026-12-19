"""Transactional, repeatable order ingestion with a rejected-row report."""
import argparse
import csv
import json
import sqlite3
from pathlib import Path
from datetime import date
from decimal import Decimal, InvalidOperation

def parse(row):
    key=row["order_id"].strip()
    if not key: raise ValueError("Missing order_id")
    when=date.fromisoformat(row["order_date"]).isoformat()
    amount=Decimal(row["amount"])
    if not amount.is_finite() or amount<0 or amount.as_tuple().exponent < -2:
        raise ValueError("Amount must be a nonnegative value with at most two decimal places")
    cents=int(amount*100)
    if cents>2**63-1: raise ValueError("Amount exceeds supported range")
    return key,when,cents

def ingest(path,connection,postgres=False):
    valid=[]; rejected=[]
    with open(path,newline="",encoding="utf-8") as file:
        reader=csv.DictReader(file)
        if not {"order_id","order_date","amount"}.issubset(reader.fieldnames or []):
            raise ValueError("CSV requires order_id, order_date, amount")
        for line,row in enumerate(reader,2):
            try: valid.append(parse(row))
            except (ValueError,InvalidOperation,TypeError,AttributeError) as e:
                rejected.append({"line":line,"reason":str(e)})
    placeholder="%s" if postgres else "?"
    values=",".join([placeholder]*3)
    with connection:
        cursor=connection.cursor()
        cursor.execute("CREATE TABLE IF NOT EXISTS orders(order_id TEXT PRIMARY KEY,order_date TEXT NOT NULL,amount_cents BIGINT NOT NULL CHECK(amount_cents>=0))")
        cursor.executemany("INSERT INTO orders(order_id,order_date,amount_cents) VALUES ("+values+") ON CONFLICT(order_id) DO UPDATE SET order_date=excluded.order_date,amount_cents=excluded.amount_cents",valid)
        cursor.execute("SELECT COUNT(*),COALESCE(SUM(amount_cents),0) FROM orders")
        count,total=cursor.fetchone()
        cursor.close()
    return {"accepted_rows":len(valid),"rejected":rejected,"warehouse_rows":count,"total_cents":int(total)}

def main():
    import os
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("csv");p.add_argument("--db",default="warehouse.db");p.add_argument("--postgres",action="store_true");p.add_argument("--report",default="etl-report.json")
    a=p.parse_args()
    if a.postgres:
        import psycopg
        conn=psycopg.connect(os.environ["DATABASE_URL"])
    else: conn=sqlite3.connect(a.db)
    try: result=ingest(a.csv,conn,a.postgres)
    finally: conn.close()
    report=json.dumps(result,indent=2)
    Path(a.report).write_text(report)
    print(report)
if __name__=="__main__":main()
