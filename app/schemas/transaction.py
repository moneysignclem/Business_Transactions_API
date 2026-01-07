from datetime import date, datetime
from decimal import Decimal
from typing import Dict, Optional

from pydantic import BaseModel, Field


class TransactionBase(BaseModel):
    transaction_id: str
    user_id: str
    merchant: str
    amount: Decimal
    currency: str
    status: str
    transaction_ts: datetime


class TransactionRead(TransactionBase):
    id: int

    model_config = {"from_attributes": True}


class IngestionResult(BaseModel):
    total_rows: int = Field(..., description="Total rows read from the CSV after cleaning")
    inserted_rows: int = Field(..., description="Rows persisted to the database")
    skipped_rows: int = Field(..., description="Rows skipped due to duplicates or validation issues")


class AnalyticsSummary(BaseModel):
    total_transactions: int
    total_amount: Decimal
    average_amount: Optional[Decimal]
    status_breakdown: Dict[str, int]


class TopMerchant(BaseModel):
    merchant: str
    transaction_count: int
    total_amount: Decimal


class DailyMetric(BaseModel):
    date: date
    transaction_count: int
    total_amount: Decimal

