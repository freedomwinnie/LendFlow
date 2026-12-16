"""Run with python -m unittest -v from the LendFlow directory."""

import unittest
from argparse import ArgumentTypeError
from decimal import Decimal

from loan import monthly_interest
from main import read_number


class InputTests(unittest.TestCase):
    def test_decimal_input(self):
        self.assertEqual(read_number("5.25"), Decimal("5.25"))

    def test_invalid_input(self):
        for value in ("-1", "NaN", "Infinity", "abc"):
            with self.subTest(value=value):
                with self.assertRaises(ArgumentTypeError):
                    read_number(value)


class MonthlyInterestTests(unittest.TestCase):
    def check_interest(self, balance, rate, expected):
        try:
            actual = monthly_interest(Decimal(balance), Decimal(rate))
        except NotImplementedError as exc:
            self.skipTest(str(exc))
        self.assertIsInstance(actual, Decimal, "Return a Decimal, not a float or a string.")
        self.assertEqual(actual, Decimal(expected))
        self.assertEqual(actual.as_tuple().exponent, -2, "Keep exactly two decimal places.")

    def test_basic_example(self):
        self.check_interest("12000.00", "6", "60.00")

    def test_basic_simple(self):
        self.check_interest("2000.00", "3", "5.00")

    def test_zero_rate(self):
        self.check_interest("12000.00", "0", "0.00")

    def test_zero_balance(self):
        self.check_interest("0.00", "5.25", "0.00")

    def test_fractional_rate(self):
        self.check_interest("12345.67", "5.25", "54.01")

    def test_half_cent_rounds_up(self):
        self.check_interest("1001.00", "6", "5.01")


if __name__ == "__main__":
    unittest.main()
