from decimal import Decimal
from sqlalchemy import Numeric, ForeignKey, String, UniqueConstraint, DateTime, func

from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column
from datetime import datetime


class Base(DeclarativeBase):
    pass


class Loan(Base):
    __tablename__ = "loans"

    id: Mapped[int] = mapped_column(primary_key=True)
    balance: Mapped[Decimal] = mapped_column(Numeric(18, 2), nullable=False)
    annual_rate_pct: Mapped[Decimal] = mapped_column(Numeric(9, 4), nullable=False)


class Payment(Base):
    __tablename__ = "payments"

    id: Mapped[int] = mapped_column(primary_key=True)
    loan_id: Mapped[int] = mapped_column(ForeignKey("loans.id"), nullable=False)
    amount: Mapped[Decimal] = mapped_column(Numeric(18, 2), nullable=False)
    interest_due: Mapped[Decimal] = mapped_column(Numeric(18, 2), nullable=False)
    principal_paid: Mapped[Decimal] = mapped_column(Numeric(18, 2), nullable=False)
    remaining_balance: Mapped[Decimal] = mapped_column(Numeric(18, 2), nullable=False)
    request_id: Mapped[str | None] = mapped_column(String(64), nullable=True)
    created_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True), nullable=True, server_default=func.now()
    )

    __table_args__ = (
        UniqueConstraint(
            "loan_id",
            "request_id",
            name="uq_payments_loan_request",
        ),
    )
