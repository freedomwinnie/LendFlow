import unittest
from decimal import Decimal

from payment_rules import all_positive_payments, principal_paid, remaining_balance
from payment_rules import payment_summary


class AllPositivePaymentsTests(unittest.TestCase):
    def test_empty_list(self):
        self.assertFalse(all_positive_payments([]))

    def test_all_positive(self):
        self.assertTrue(all_positive_payments([Decimal("100.00"), Decimal("50.00")]))

    def test_contains_zero(self):
        self.assertFalse(all_positive_payments([Decimal("100.00"), Decimal("0.00")]))

    def test_contains_negative(self):
        self.assertFalse(all_positive_payments([Decimal("100.00"), Decimal("-20.00")]))


class PrincipalPaidTests(unittest.TestCase):
    def test_payment_above_interest(self):
        self.assertEqual(
            principal_paid(Decimal("100.00"), Decimal("60.00")), Decimal("40.00")
        )

    def test_payment_equals_interest(self):
        self.assertEqual(
            principal_paid(Decimal("60.00"), Decimal("60.00")), Decimal("0.00")
        )

    def test_payment_below_interest(self):
        self.assertEqual(
            principal_paid(Decimal("50.00"), Decimal("60.00")), Decimal("0.00")
        )

    def test_zero_payment(self):
        self.assertEqual(
            principal_paid(Decimal("0.00"), Decimal("60.00")), Decimal("0.00")
        )


class RemainingBalanceTest(unittest.TestCase):
    def test_partial_payment(self):
        self.assertEqual(
            remaining_balance(Decimal("12000.00"), Decimal("1000.00")),
            Decimal("11000.00"),
        )

    def test_full_payment(self):
        self.assertEqual(
            remaining_balance(Decimal("12000.00"), Decimal("12000.00")), Decimal("0.00")
        )

    def test_zero_payment(self):
        self.assertEqual(
            remaining_balance(Decimal("12000.00"), Decimal("0.00")), Decimal("12000.00")
        )

    def test_over_payment(self):
        with self.assertRaises(ValueError):
            remaining_balance(Decimal("100.00"), Decimal("110.00"))


class PaymentSummaryTest(unittest.TestCase):
    def test_standard_payment(self):
        self.assertEqual(
            payment_summary(Decimal("12000"), Decimal("6"), Decimal("100.00")),
            {
                "interest_due": Decimal("60"),
                "principal_paid": Decimal("40"),
                "remaining_balance": Decimal("11960"),
            },
        )

    def test_payment_below_interest(self):
        self.assertEqual(
            payment_summary(Decimal("12000"), Decimal("6"), Decimal("50.00")),
            {
                "interest_due": Decimal("60"),
                "principal_paid": Decimal("0"),
                "remaining_balance": Decimal("12000"),
            },
        )

    def test_full_payment(self):
        self.assertEqual(
            payment_summary(Decimal("12000"), Decimal("6"), Decimal("12060.00")),
            {
                "interest_due": Decimal("60"),
                "principal_paid": Decimal("12000"),
                "remaining_balance": Decimal("0"),
            },
        )

    def test_over_payment(self):
        with self.assertRaises(ValueError):
            payment_summary(Decimal("100.00"), Decimal("6"), Decimal("110.00"))
