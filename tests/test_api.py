import unittest
from unittest.mock import patch
from decimal import Decimal
from fastapi.testclient import TestClient
from models import Loan
from api import app


class HealthApiTests(unittest.TestCase):
    def test_health(self):
        with TestClient(app) as client:
            response = client.get("/health")
            self.assertEqual(200, response.status_code)
            self.assertEqual({"status": "ok"}, response.json())


class MonthlyInterestApiTests(unittest.TestCase):
    def test_standard_interest(self):
        with TestClient(app) as client:
            response = client.get(
                "/monthly-interest",
                params={"balance": "12000.00", "annual_rate_pct": "6"},
            )

            self.assertEqual(200, response.status_code)
            self.assertEqual({"interest": "60.00"}, response.json())

    def test_negative_balance(self):
        with TestClient(app) as client:
            response = client.get(
                "/monthly-interest",
                params={"balance": "-1", "annual_rate_pct": "6"},
            )

            self.assertEqual(422, response.status_code)

    def test_negative_rate(self):
        with TestClient(app) as client:
            response = client.get(
                "/monthly-interest",
                params={"balance": "12000.00", "annual_rate_pct": "-6"},
            )

            self.assertEqual(422, response.status_code)

    def test_missing_rate(self):
        with TestClient(app) as client:
            response = client.get(
                "/monthly-interest",
                params={
                    "balance": "12000.00",
                },
            )

            self.assertEqual(422, response.status_code)

    def test_invalid_balance(self):
        with TestClient(app) as client:
            response = client.get(
                "/monthly-interest",
                params={"balance": "abc", "annual_rate_pct": "6"},
            )

            self.assertEqual(422, response.status_code)

    def test_zero_balance(self):
        with TestClient(app) as client:
            response = client.get(
                "/monthly-interest",
                params={"balance": "0.00", "annual_rate_pct": "6"},
            )

            self.assertEqual(200, response.status_code)
            self.assertEqual({"interest": "0.00"}, response.json())

    def test_zero_rate(self):
        with TestClient(app) as client:
            response = client.get(
                "/monthly-interest",
                params={"balance": "100.00", "annual_rate_pct": "0"},
            )

            self.assertEqual(200, response.status_code)
            self.assertEqual({"interest": "0.00"}, response.json())

    def test_rounding(self):
        with TestClient(app) as client:
            response = client.get(
                "/monthly-interest",
                params={"balance": "1001.00", "annual_rate_pct": "6"},
            )

            self.assertEqual(200, response.status_code)
            self.assertEqual({"interest": "5.01"}, response.json())


class PaymentSummaryApiTest(unittest.TestCase):
    def test_standard_payment(self):
        with TestClient(app) as client:
            response = client.post(
                "/payment-summary",
                json={
                    "balance": "12000.00",
                    "annual_rate_pct": "6",
                    "payment": "100.00",
                },
            )
            self.assertEqual(200, response.status_code)
            self.assertEqual(
                {
                    "interest_due": "60.00",
                    "principal_paid": "40.00",
                    "remaining_balance": "11960.00",
                },
                response.json(),
            )

    def test_over_payment(self):
        with TestClient(app) as client:
            response = client.post(
                "/payment-summary",
                json={
                    "balance": "100.00",
                    "annual_rate_pct": "6",
                    "payment": "110.00",
                },
            )
            self.assertEqual(400, response.status_code)
            self.assertEqual(
                {"detail": "Principal Amount exceeds the balance"}, response.json()
            )

    def test_negative_payment(self):
        with TestClient(app) as client:
            response = client.post(
                "/payment-summary",
                json={
                    "balance": "100.00",
                    "annual_rate_pct": "6",
                    "payment": "-10.00",
                },
            )
            self.assertEqual(422, response.status_code)

    def test_missing_payment(self):
        with TestClient(app) as client:
            response = client.post(
                "/payment-summary",
                json={
                    "balance": "100.00",
                    "annual_rate_pct": "6",
                },
            )
            self.assertEqual(422, response.status_code)

    def test_zero_payment(self):
        with TestClient(app) as client:
            response = client.post(
                "/payment-summary",
                json={
                    "balance": "12000.00",
                    "annual_rate_pct": "6",
                    "payment": "0.00",
                },
            )
            self.assertEqual(200, response.status_code)
            self.assertEqual(
                {
                    "interest_due": "60.00",
                    "principal_paid": "0.00",
                    "remaining_balance": "12000.00",
                },
                response.json(),
            )

    def test_full_payment(self):
        with TestClient(app) as client:
            response = client.post(
                "/payment-summary",
                json={
                    "balance": "12000.00",
                    "annual_rate_pct": "6",
                    "payment": "12060.00",
                },
            )
            self.assertEqual(200, response.status_code)
            self.assertEqual(
                {
                    "interest_due": "60.00",
                    "principal_paid": "12000.00",
                    "remaining_balance": "0.00",
                },
                response.json(),
            )


class LoanApiTests(unittest.TestCase):
    def test_loan_not_found(self):
        with patch("api.get_loan", return_value=None) as mock_get_loan:
            with TestClient(app) as client:
                response = client.get("/loans/999")

            mock_get_loan.assert_called_once_with(999)
            self.assertEqual(404, response.status_code)
            self.assertEqual({"detail": "Loan not found"}, response.json())

    def test_loan_found(self):
        loan = Loan(
            id=2, balance=Decimal("25000.00"), annual_rate_pct=Decimal("5.2500")
        )
        with patch("api.get_loan", return_value=loan) as mock_get_loan:
            with TestClient(app) as client:
                response = client.get("/loans/2")

            mock_get_loan.assert_called_once_with(2)
            self.assertEqual(200, response.status_code)
            self.assertEqual(
                {"id": 2, "balance": "25000.00", "annual_rate_pct": "5.2500"},
                response.json(),
            )

    def test_zero_loan_id(self):
        with patch("api.get_loan") as mock_get_loan:
            with TestClient(app) as client:
                response = client.get("/loans/0")

            mock_get_loan.assert_not_called()
            self.assertEqual(422, response.status_code)

    def test_negative_loan_id(self):
        with patch("api.get_loan") as mock_get_loan:
            with TestClient(app) as client:
                response = client.get("/loans/-1")

            mock_get_loan.assert_not_called()
            self.assertEqual(422, response.status_code)

    def test_invalid_loan_id(self):
        with patch("api.get_loan") as mock_get_loan:
            with TestClient(app) as client:
                response = client.get("/loans/abc")

            mock_get_loan.assert_not_called()
            self.assertEqual(422, response.status_code)

    def test_create_loan(self):
        with patch("api.save_loan", return_value=3) as mock_save_loan:
            with TestClient(app) as client:
                response = client.post(
                    "/loans", json={"balance": "12000.00", "annual_rate_pct": "6"}
                )
            mock_save_loan.assert_called_once_with(Decimal("12000.00"), Decimal("6"))
            self.assertEqual(201, response.status_code)
            self.assertEqual({"id": 3}, response.json())

    def test_create_loan_with_negative_balance(self):
        with patch("api.save_loan") as mock_save_loan:
            with TestClient(app) as client:
                response = client.post(
                    "/loans", json={"balance": "-1.00", "annual_rate_pct": "6"}
                )
            mock_save_loan.assert_not_called()
            self.assertEqual(422, response.status_code)

    def test_create_loan_with_negative_rate(self):
        with patch("api.save_loan") as mock_save_loan:
            with TestClient(app) as client:
                response = client.post(
                    "/loans", json={"balance": "1.00", "annual_rate_pct": "-6"}
                )
            mock_save_loan.assert_not_called()
            self.assertEqual(422, response.status_code)

    def test_create_loan_without_rate(self):
        with patch("api.save_loan") as mock_save_loan:
            with TestClient(app) as client:
                response = client.post("/loans", json={"balance": "1.00"})
            mock_save_loan.assert_not_called()
            self.assertEqual(422, response.status_code)

    def test_create_loan_balance_precision(self):
        with patch("api.save_loan") as mock_save_loan:
            with TestClient(app) as client:
                response = client.post(
                    "/loans", json={"balance": "1.001", "annual_rate_pct": "6"}
                )
            mock_save_loan.assert_not_called()
            self.assertEqual(422, response.status_code)

    def test_create_loan_rate_precision(self):
        with patch("api.save_loan") as mock_save_loan:
            with TestClient(app) as client:
                response = client.post(
                    "/loans", json={"balance": "1.00", "annual_rate_pct": "6.00001"}
                )
            mock_save_loan.assert_not_called()
            self.assertEqual(422, response.status_code)
