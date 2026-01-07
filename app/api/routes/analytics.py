from datetime import date
from typing import List

from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.api.deps import get_db
from app.schemas.transaction import AnalyticsSummary, DailyMetric, TopMerchant
from app.services.analytics import get_daily_metrics, get_summary, get_top_merchants

router = APIRouter(tags=["analytics"])


@router.get("/summary", response_model=AnalyticsSummary, summary="Get aggregate transaction summary")
def analytics_summary(db: Session = Depends(get_db)) -> AnalyticsSummary:
    return get_summary(db)


@router.get(
    "/top-merchants",
    response_model=List[TopMerchant],
    summary="Top merchants by transaction volume",
)
def analytics_top_merchants(
    limit: int = Query(5, ge=1, le=50, description="Maximum merchants to return"),
    db: Session = Depends(get_db),
) -> List[TopMerchant]:
    return get_top_merchants(db, limit=limit)


@router.get(
    "/daily",
    response_model=List[DailyMetric],
    summary="Daily transaction totals",
)
def analytics_daily(
    start: date | None = Query(None, description="Start date (inclusive, YYYY-MM-DD)"),
    end: date | None = Query(None, description="End date (inclusive, YYYY-MM-DD)"),
    db: Session = Depends(get_db),
) -> List[DailyMetric]:
    return get_daily_metrics(db, start_date=start, end_date=end)

