import unittest
import sqlite3
from pipeline import ingest,parse
class PipelineTests(unittest.TestCase):
    def test_repeatable_load(self):
        db=sqlite3.connect(":memory:")
        first=ingest("orders.csv",db)
        second=ingest("orders.csv",db)
        self.assertEqual(first,second)
        self.assertEqual(second["warehouse_rows"],2)
        self.assertEqual(second["total_cents"],14280)
        self.assertEqual(len(first["rejected"]),2)
        db.close()
    def test_invalid_precision(self):
        with self.assertRaises(ValueError): parse({"order_id":"a","order_date":"2026-01-01","amount":"1.001"})
