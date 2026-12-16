from decimal import Decimal
from loan import monthly_interest


def all_positive_payments(payments: list[Decimal]) -> bool:
    if not payments:
        return False
    for payment in payments:
        if payment <= 0:
            return False
    return True


def principal_paid(payment: Decimal, interest: Decimal) -> Decimal:

    if payment > interest:
        principal_portion = payment - interest
    else:
        principal_portion = Decimal("0.00")

    return principal_portion


def remaining_balance(balance: Decimal, principal_amount: Decimal) -> Decimal:
    if principal_amount > balance:
        raise ValueError("Principal Amount exceeds the balance")
    else:
        return balance - principal_amount


def payment_summary(
    balance: Decimal, annual_rate_pct: Decimal, payment: Decimal
) -> dict[str, Decimal]:
    interest_amount = monthly_interest(balance, annual_rate_pct)
    principal_portion = principal_paid(payment, interest_amount)
    new_balance = remaining_balance(balance, principal_portion)

    return {
        "interest_due": interest_amount,
        "principal_paid": principal_portion,
        "remaining_balance": new_balance,
    }
