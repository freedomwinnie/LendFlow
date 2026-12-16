"""Loan calculations for the LendFlow training project."""

from decimal import Decimal, ROUND_HALF_UP


def monthly_interest(balance: Decimal, annual_rate_pct: Decimal) -> Decimal:
    """Return one month's interest, rounded to cents using ROUND_HALF_UP.

    Inputs are non-negative. An annual rate of 6% is passed as Decimal("6").
    Example: a balance of 12000.00 at 6% gives 60.00.
    """
    monthly_amount = balance * (annual_rate_pct / 100) / 12
    return monthly_amount.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
