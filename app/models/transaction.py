from datetime import datetime

from sqlalchemy import Column, DateTime, Index, Integer, Numeric, String, func

from app.db.base import Base


class Transaction(Base):
    __tablename__ = "transactions"
    __table_args__ = (Index("idx_transactions_merchant_ts", "merchant", "transaction_ts"),)

    id = Column(Integer, primary_key=True, index=True)
    transaction_id = Column(String(64), nullable=False, unique=True, index=True)
    user_id = Column(String(64), nullable=False, index=True)
    merchant = Column(String(128), nullable=False, index=True)
    amount = Column(Numeric(14, 2), nullable=False)
    currency = Column(String(3), nullable=False)
    status = Column(String(32), nullable=False)
    transaction_ts = Column(DateTime(timezone=True), nullable=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    updated_at = Column(
        DateTime(timezone=True),
        server_default=func.now(),
        onupdate=func.now(),
        nullable=False,
    )

    def __repr__(self) -> str:  # pragma: no cover - debug helper
        return (
            f"<Transaction id={self.id} tx_id={self.transaction_id} amount={self.amount} "
            f"status={self.status} ts={self.transaction_ts}>"
        )

