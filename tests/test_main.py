import subprocess
import sys
import unittest
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]


class MainCliTests(unittest.TestCase):
    def test_without_payment(self):
        result = subprocess.run(
            [
                sys.executable,
                "main.py",
                "--balance",
                "12000",
                "--rate",
                "6",
            ],
            cwd=PROJECT_ROOT,
            capture_output=True,
            text=True,
        )
        self.assertEqual(result.returncode, 0)
        self.assertEqual(result.stderr, "")
        self.assertIn("First month's interest: CAD 60.00", result.stdout)

    def test_with_payment(self):
        result = subprocess.run(
            [
                sys.executable,
                "main.py",
                "--balance",
                "12000",
                "--rate",
                "6",
                "--payment",
                "100",
            ],
            cwd=PROJECT_ROOT,
            capture_output=True,
            text=True,
        )
        self.assertEqual(result.returncode, 0)
        self.assertEqual(result.stderr, "")

        self.assertIn("Interest due: CAD 60.00", result.stdout)
        self.assertIn("Principal paid: CAD 40.00", result.stdout)
        self.assertIn("Remaining balance: CAD 11,960.00", result.stdout)

    def test_zero_payment(self):
        result = subprocess.run(
            [
                sys.executable,
                "main.py",
                "--balance",
                "12000",
                "--rate",
                "6",
                "--payment",
                "0",
            ],
            cwd=PROJECT_ROOT,
            capture_output=True,
            text=True,
        )
        self.assertEqual(result.returncode, 0)
        self.assertEqual(result.stderr, "")
        self.assertIn("Interest due: CAD 60.00", result.stdout)
        self.assertIn("Principal paid: CAD 0.00", result.stdout)
        self.assertIn("Remaining balance: CAD 12,000.00", result.stdout)

    def test_over_payment(self):
        result = subprocess.run(
            [
                sys.executable,
                "main.py",
                "--balance",
                "100",
                "--rate",
                "6",
                "--payment",
                "110",
            ],
            cwd=PROJECT_ROOT,
            capture_output=True,
            text=True,
        )
        self.assertEqual(result.returncode, 1)
        self.assertEqual(result.stderr, "")
        self.assertIn("exceeds the balance", result.stdout)
