from decimal import Decimal
from sqlalchemy.orm import Session
from sqlalchemy import select, func
from database import engine
from models import Loan, Payment
from payment_rules import payment_summary


class LoanNotFoundError(ValueError):
    pass


class PaymentRequestConflictError(ValueError):
    pass


def save_loan(balance: Decimal, annual_rate_pct: Decimal) -> int:
    with Session(engine) as session:
        loan = Loan(balance=balance, annual_rate_pct=annual_rate_pct)
        session.add(loan)
        session.commit()
        return loan.id


def get_loan(loan_id: int) -> Loan | None:
    with Session(engine) as session:
        loan = session.get(Loan, loan_id)
        return loan


def record_payment(loan_id: int, amount: Decimal, request_id: str | None = None) -> int:
    if not amount.is_finite():
        raise ValueError("Amount is infinite")
    elif amount <= 0:
        raise ValueError("Amount can't be negative or zero")
    elif amount > Decimal("9999999999999999.99"):
        raise ValueError("Amount is too large")
    elif amount != amount.quantize(Decimal("0.01")):
        raise ValueError("Decimal places should be 2")

    if request_id is not None:
        if not isinstance(request_id, str):
            raise ValueError("Request Id is not a String")
        elif len(request_id) > 64:
            raise ValueError("Request Id is too long, max is 64")
        elif request_id.strip() == "" or request_id.strip() != request_id:
            raise ValueError("Request Id is empty or contains empty space")

    with Session(engine) as session:
        with session.begin():
            loan = session.get(Loan, loan_id, with_for_update=True)
            if loan is None:
                raise LoanNotFoundError("Loan not found")
            else:
                if request_id is not None:
                    payment = session.scalar(
                        select(Payment).where(
                            Payment.loan_id == loan_id, Payment.request_id == request_id
                        )
                    )
                    if payment is not None:
                        # compare amount
                        if payment.amount != amount:
                            raise PaymentRequestConflictError("Payment amount conflict")
                        else:
                            return payment.id

                result = payment_summary(loan.balance, loan.annual_rate_pct, amount)
                loan.balance = result["remaining_balance"]
                payment = Payment(
                    loan_id=loan.id,
                    request_id=request_id,
                    amount=amount,
                    interest_due=result["interest_due"],
                    principal_paid=result["principal_paid"],
                    remaining_balance=result["remaining_balance"],
                )
                session.add(payment)
                session.flush()
                payment_id = payment.id
    return payment_id


def get_loan_payments(
    loan_id: int, limit: int = 20, offset: int = 0
) -> tuple[list[Payment], int]:
    with Session(engine) as session:
        loan = session.get(Loan, loan_id)
        if loan is None:
            raise LoanNotFoundError("Loan not found")
        else:
            payments = session.scalars(
                select(Payment)
                .where(Payment.loan_id == loan_id)
                .order_by(Payment.id)
                .limit(limit)
                .offset(offset)
            ).all()

            total = session.scalar(
                select(func.count())
                .select_from(Payment)
                .where(Payment.loan_id == loan_id)
            )
    return payments, total


if __name__ == "__main__":
    loan = get_loan(1)
    if loan is None:
        print("Loan not found")
    else:
        print(
            f"Loan ID: {loan.id} Loan Balance: {loan.balance} Load Rate: {loan.annual_rate_pct}"
        )
