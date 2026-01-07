from decimal import Decimal
from pathlib import Path

import pandas as pd

from app.models.transaction import Transaction
from app.services.ingestion import clean_transaction_df, ingest_csv


def test_clean_transaction_df_filters_invalid_status():
    raw = pd.DataFrame(
        [
            {
                "transaction_id": "t1",
                "user_id": "u1",
                "merchant": "Store",
                "amount": "10.5",
                "currency": "usd",
                "status": "completed",
                "transaction_ts": "2023-01-01T10:00:00Z",
            },
            {
                "transaction_id": "t2",
                "user_id": "u2",
                "merchant": "Store",
                "amount": "9",
                "currency": "usd",
                "status": "bad_status",
                "transaction_ts": "2023-01-01T10:00:00Z",
            },
        ]
    )

    cleaned = clean_transaction_df(raw)
    assert len(cleaned) == 1
    assert cleaned.iloc[0]["transaction_id"] == "t1"
    assert cleaned.iloc[0]["status"] == "completed"


def test_ingest_csv_persists_transactions(db_session, tmp_path):
    csv_content = (
        "transaction_id,user_id,merchant,amount,currency,status,transaction_ts\n"
        "t1,u1,Store A,10.50,USD,completed,2023-01-01T10:00:00Z\n"
        "t1,u1,Store A,10.50,USD,completed,2023-01-01T10:00:00Z\n"  # duplicate tx_id
        "t2,u2,Store B,5.00,USD,pending,2023-01-02T12:00:00Z\n"
    )
    file_path = tmp_path / "transactions.csv"
    file_path.write_text(csv_content)

    result = ingest_csv(str(file_path), db_session, chunk_size=2)

    assert result.inserted_rows == 2
    assert result.skipped_rows == 1
    stored = db_session.query(Transaction).order_by(Transaction.transaction_id).all()
    assert len(stored) == 2
    assert stored[0].amount == Decimal("10.50")

