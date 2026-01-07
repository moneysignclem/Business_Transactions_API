import logging
import os
from decimal import Decimal
from typing import Iterable

import pandas as pd
from sqlalchemy.orm import Session

from app.models.transaction import Transaction
from app.schemas.transaction import IngestionResult

logger = logging.getLogger(__name__)

REQUIRED_COLUMNS = {
    "transaction_id",
    "user_id",
    "merchant",
    "amount",
    "currency",
    "status",
    "transaction_ts",
}

VALID_STATUSES = {"pending", "completed", "failed", "refunded"}


def _normalize_columns(columns: Iterable[str]) -> list[str]:
    return [col.strip().lower().replace(" ", "_") for col in columns]


def clean_transaction_df(df: pd.DataFrame) -> pd.DataFrame:
    """Validate and clean a raw transactions DataFrame."""
    normalized_columns = _normalize_columns(df.columns)
    df = df.copy()
    df.columns = normalized_columns

    missing = REQUIRED_COLUMNS - set(df.columns)
    if missing:
        raise ValueError(f"Missing required columns: {', '.join(sorted(missing))}")

    df = df[list(REQUIRED_COLUMNS)]
    df = df.drop_duplicates(subset=["transaction_id"])

    df["transaction_id"] = df["transaction_id"].astype(str).str.strip()
    df["user_id"] = df["user_id"].astype(str).str.strip()
    df["merchant"] = df["merchant"].astype(str).str.strip()
    df["currency"] = df["currency"].astype(str).str.strip().str.upper()
    df["status"] = df["status"].astype(str).str.strip().str.lower()

    df["amount"] = pd.to_numeric(df["amount"], errors="coerce")
    df["transaction_ts"] = pd.to_datetime(df["transaction_ts"], errors="coerce", utc=True)

    df = df[df["status"].isin(VALID_STATUSES)]
    df = df.dropna(
        subset=["transaction_id", "user_id", "merchant", "amount", "currency", "status", "transaction_ts"]
    )

    return df


def ingest_csv(file_path: str, db: Session, chunk_size: int = 5000) -> IngestionResult:
    """Ingest a CSV file into the database."""
    if not os.path.exists(file_path):
        raise FileNotFoundError(f"File not found: {file_path}")

    raw_df = pd.read_csv(file_path)
    cleaned_df = clean_transaction_df(raw_df)
    total_rows = len(cleaned_df)
    inserted_rows = 0
    skipped_rows = 0

    logger.info("Starting ingestion", extra={"rows": total_rows})

    chunk_size = max(chunk_size, 1)
    for start in range(0, total_rows, chunk_size):
        chunk = cleaned_df.iloc[start : start + chunk_size]
        if chunk.empty:
            continue

        tx_ids = chunk["transaction_id"].tolist()
        existing_ids = {
            row[0]
            for row in db.query(Transaction.transaction_id)
            .filter(Transaction.transaction_id.in_(tx_ids))
            .all()
        }

        to_insert: list[Transaction] = []
        for _, row in chunk.iterrows():
            if row["transaction_id"] in existing_ids:
                skipped_rows += 1
                continue

            txn = Transaction(
                transaction_id=row["transaction_id"],
                user_id=row["user_id"],
                merchant=row["merchant"],
                amount=Decimal(str(row["amount"])),
                currency=row["currency"],
                status=row["status"],
                transaction_ts=row["transaction_ts"].to_pydatetime(),
            )
            to_insert.append(txn)

        if to_insert:
            db.add_all(to_insert)
            db.commit()
            inserted_rows += len(to_insert)

    logger.info(
        "Ingestion complete",
        extra={"total_rows": total_rows, "inserted_rows": inserted_rows, "skipped_rows": skipped_rows},
    )

    return IngestionResult(total_rows=total_rows, inserted_rows=inserted_rows, skipped_rows=skipped_rows)

