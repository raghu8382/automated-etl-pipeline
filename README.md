# Automated Etl Pipeline

Ingest orders, validate and quarantine invalid rows, and idempotently load a transactional SQLite or PostgreSQL warehouse.

## Quick start
Requires Python 3.11+.
```bash
python -m venv .venv
# Activate .venv for your operating system, then:
python -m pip install -r requirements.txt
python pipeline.py orders.csv --db warehouse.db
```

## Test
```bash
python -m unittest discover -v
```

All bundled data is synthetic. This is a starting-point open-source project;
no real-world deployment or adoption is claimed. AI-assisted implementation;
review the source and tests before relying on results.

## License
MIT (see LICENSE). Contributions welcome; see CONTRIBUTING.md.

## Architecture and usage
CSV → exact cents and ISO date validation → transactional upsert by order ID →
warehouse and JSON quarantine report. Running the same file twice does not
duplicate rows; latest valid data wins for each order ID.
For PostgreSQL set DATABASE_URL in the environment (not in Git) and run with
`--postgres`. SQLite is the default. Docker: build with `docker build -t orders-etl .`
then run `docker run --rm orders-etl`. Use a persistent volume for production storage.
