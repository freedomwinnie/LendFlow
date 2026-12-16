"""Run one example or supply a balance and an annual percentage rate."""

import argparse
from decimal import Decimal, InvalidOperation

from loan import monthly_interest
from payment_rules import payment_summary


def read_number(value: str) -> Decimal:
    try:
        number = Decimal(value)
    except InvalidOperation:
        raise argparse.ArgumentTypeError(
            "Enter a number, such as 12000 or 5.25."
        ) from None
    if not number.is_finite() or number < 0:
        raise argparse.ArgumentTypeError("Enter a finite, non-negative number.")
    return number


def main() -> int:
    parser = argparse.ArgumentParser(
        description="LendFlow | First month's interest (practice model)"
    )
    parser.add_argument("--balance", type=read_number, default=Decimal("12000.00"))
    parser.add_argument(
        "--rate",
        type=read_number,
        default=Decimal("6"),
        help="Annual percentage rate, e.g. 6 for 6%%",
    )
    parser.add_argument(
        "--payment", type=read_number, default=None, help="Payment amount"
    )
    args = parser.parse_args()
    print(f"Opening balance: CAD {args.balance:,.2f}")
    print(f"Annual rate: {args.rate}%")
    try:
        if args.payment is None:
            interest = monthly_interest(args.balance, args.rate)
            print(f"First month's interest: CAD {interest:,.2f}")
        else:
            summary = payment_summary(args.balance, args.rate, args.payment)
            print(f"Interest due: CAD {summary['interest_due']:,.2f}")
            print(f"Principal paid: CAD {summary['principal_paid']:,.2f}")
            print(f"Remaining balance: CAD {summary['remaining_balance']:,.2f}")
    except NotImplementedError as exc:
        print(exc)
        return 1
    except ValueError as exc:
        print(exc)
        return 1

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
