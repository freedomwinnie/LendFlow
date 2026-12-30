from database import engine
from models import Base, Loan
from decimal import Decimal
from sqlalchemy import select
from sqlalchemy.orm import Session


def create_tables() -> None:
    Base.metadata.create_all(engine)


def seed_loans() -> None:
    with Session(engine) as session:
        if session.scalar(select(Loan).limit(1)) is not None:
            return
        session.add_all(
            [
                Loan(
                    id=104, balance=Decimal("12000.00"), annual_rate_pct=Decimal("5.25")
                ),
                Loan(
                    id=105, balance=Decimal("9500.00"), annual_rate_pct=Decimal("4.75")
                ),
                Loan(
                    id=106, balance=Decimal("20000.00"), annual_rate_pct=Decimal("3.95")
                ),
            ]
        )
        session.commit()


if __name__ == "__main__":
    create_tables()
    seed_loans()
    print("Database tables ready.")
