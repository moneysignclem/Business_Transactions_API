from datetime import date, datetime, time, timezone
from decimal import Decimal
from typing import List

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.models.transaction import Transaction
from app.schemas.transaction import AnalyticsSummary, DailyMetric, TopMerchant


def _as_utc(dt: datetime) -> datetime:
    if dt.tzinfo is None:
        return dt.replace(tzinfo=timezone.utc)
    return dt.astimezone(timezone.utc)


def get_summary(db: Session) -> AnalyticsSummary:
    total_count, total_amount, avg_amount = db.execute(
        select(
            func.count(Transaction.id),
            func.coalesce(func.sum(Transaction.amount), 0),
            func.avg(Transaction.amount),
        )
    ).one()

    status_rows = db.execute(
        select(Transaction.status, func.count()).group_by(Transaction.status)
    ).all()

    return AnalyticsSummary(
        total_transactions=total_count or 0,
        total_amount=Decimal(str(total_amount or 0)),
        average_amount=Decimal(str(avg_amount)) if avg_amount is not None else None,
        status_breakdown={status: count for status, count in status_rows},
    )


def get_top_merchants(db: Session, limit: int = 5) -> List[TopMerchant]:
    rows = db.execute(
        select(
            Transaction.merchant,
            func.count(Transaction.id).label("transaction_count"),
            func.coalesce(func.sum(Transaction.amount), 0).label("total_amount"),
        )
        .group_by(Transaction.merchant)
        .order_by(func.coalesce(func.sum(Transaction.amount), 0).desc())
        .limit(limit)
    ).all()

    return [
        TopMerchant(
            merchant=row.merchant,
            transaction_count=row.transaction_count,
            total_amount=Decimal(str(row.total_amount)),
        )
        for row in rows
    ]


def get_daily_metrics(db: Session, start_date: date | None = None, end_date: date | None = None) -> List[DailyMetric]:
    stmt = (
        select(
            func.date(Transaction.transaction_ts).label("day"),
            func.count(Transaction.id).label("transaction_count"),
            func.coalesce(func.sum(Transaction.amount), 0).label("total_amount"),
        )
        .group_by(func.date(Transaction.transaction_ts))
        .order_by(func.date(Transaction.transaction_ts))
    )

    if start_date:
        stmt = stmt.where(Transaction.transaction_ts >= _as_utc(datetime.combine(start_date, time.min)))
    if end_date:
        stmt = stmt.where(Transaction.transaction_ts <= _as_utc(datetime.combine(end_date, time.max)))

    rows = db.execute(stmt).all()
    return [
        DailyMetric(
            date=row.day,
            transaction_count=row.transaction_count,
            total_amount=Decimal(str(row.total_amount)),
        )
        for row in rows
    ]

