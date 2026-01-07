# Transaction Analytics Platform

Python/FastAPI service that ingests CSV transaction data, cleans and validates it with pandas, stores it via SQLAlchemy, and exposes analytics endpoints. The project is structured for junior developers but follows production-minded practices (clean architecture, logging, tests, Docker).

## Features
- CSV ingestion with column validation, type coercion, duplicate handling, and status whitelisting.
- SQLAlchemy models and services; SQLite by default, Postgres via `DATABASE_URL`.
- REST endpoints for ingestion, summary analytics, top merchants, and daily metrics.
- Centralized logging configuration and error handling.
- Pytest suite using an isolated SQLite database.
- Dockerfile and docker-compose with Postgres service.

## Tech Stack
- FastAPI, Uvicorn
- SQLAlchemy ORM
- Pandas for data cleaning
- Pydantic Settings for configuration
- Postgres (compose) / SQLite (local default)

## Project Layout
```
app/
  api/             # FastAPI routers
  core/            # config + logging
  db/              # engine/session/base
  models/          # SQLAlchemy models
  schemas/         # Pydantic schemas
  services/        # ingestion + analytics logic
  main.py          # FastAPI application
tests/             # pytest suite
Dockerfile
docker-compose.yml
requirements.txt
```

## Getting Started (Local)
1) Create a virtual env and install deps:
```
python -m venv .venv
.venv\Scripts\activate   # Windows
pip install --upgrade pip
pip install -r requirements.txt
```
2) Run the API (uses local SQLite by default):
```
uvicorn app.main:app --reload
```
3) Open docs: http://localhost:8000/docs

## Environment
- Copy `.env.example` to `.env` and adjust:
```
DATABASE_URL=postgresql+psycopg2://app:app@db:5432/transactions
LOG_LEVEL=INFO
INGESTION_CHUNK_SIZE=5000
```
Without `.env`, the app falls back to `sqlite:///./data/transactions.db`.

## Docker
```
docker compose up --build
```
The API runs on port 8000; Postgres on 5432 with the credentials above.

## API Overview
- `POST /api/ingest` — Upload a CSV file. Returns inserted/ skipped counts.
- `GET  /api/analytics/summary` — Totals and status breakdown.
- `GET  /api/analytics/top-merchants?limit=5` — Top merchants by volume.
- `GET  /api/analytics/daily?start=2023-01-01&end=2023-01-31` — Daily totals.

## CSV Expectations
Required columns (case-insensitive): `transaction_id,user_id,merchant,amount,currency,status,transaction_ts`
- `amount` coerced to decimal; invalid rows dropped.
- `transaction_ts` parsed to UTC timestamp; invalid rows dropped.
- `status` must be one of `pending,completed,failed,refunded`.
- Duplicate `transaction_id` rows are ignored (first wins).

## Testing
```
pytest
```
Tests run against an in-memory SQLite database and override FastAPI dependencies.

## Notes on Clean Architecture
- Routers are thin; they delegate to service layers (`services/*`).
- DB access is isolated in services; schemas decouple API contracts from models.
- Config and logging are centralized and injected via dependencies where needed.

## Next Improvements (ideas)
- Add Alembic migrations.
- Support async SQLAlchemy.
- Add auth/ RBAC around ingestion and analytics.

