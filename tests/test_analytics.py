from datetime import datetime, timezone
from decimal import Decimal

from app.models.transaction import Transaction
from app.services.analytics import get_daily_metrics, get_summary, get_top_merchants


def _seed_transactions(db_session):
    txs = [
        Transaction(
            transaction_id="t1",
            user_id="u1",
            merchant="Store A",
            amount=Decimal("10.00"),
            currency="USD",
            status="completed",
            transaction_ts=datetime(2023, 1, 1, 10, 0, tzinfo=timezone.utc),
        ),
        Transaction(
            transaction_id="t2",
            user_id="u2",
            merchant="Store B",
            amount=Decimal("20.00"),
            currency="USD",
            status="pending",
            transaction_ts=datetime(2023, 1, 2, 12, 0, tzinfo=timezone.utc),
        ),
        Transaction(
            transaction_id="t3",
            user_id="u3",
            merchant="Store B",
            amount=Decimal("15.00"),
            currency="USD",
            status="completed",
            transaction_ts=datetime(2023, 1, 2, 14, 0, tzinfo=timezone.utc),
        ),
    ]
    db_session.add_all(txs)
    db_session.commit()


def test_get_summary(db_session):
    _seed_transactions(db_session)
    summary = get_summary(db_session)
    assert summary.total_transactions == 3
    assert summary.total_amount == Decimal("45.00")
    assert summary.status_breakdown["completed"] == 2


def test_get_top_merchants(db_session):
    _seed_transactions(db_session)
    top = get_top_merchants(db_session, limit=1)
    assert len(top) == 1
    assert top[0].merchant == "Store B"
    assert top[0].transaction_count == 2


def test_get_daily_metrics(db_session):
    _seed_transactions(db_session)
    metrics = get_daily_metrics(db_session)
    assert len(metrics) == 2
    day1 = metrics[0]
    assert str(day1.date) == "2023-01-01"
    assert day1.transaction_count == 1

