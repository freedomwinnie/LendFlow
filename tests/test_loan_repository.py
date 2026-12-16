import os
import unittest
from unittest.mock import patch
from sqlalchemy import create_engine, text, delete, select, event
from sqlalchemy.orm import Session
from models import Base, Loan, Payment
from loan_repository import save_loan, get_loan, record_payment
from decimal import Decimal
from fastapi.testclient import TestClient
from api import app


class LoanRepositoryTests(unittest.TestCase):
    def test_database_connection(self):
        with self.test_engine.connect() as connection:
            result = connection.execute(text("SELECT 1"))
            actual = result.scalar_one()

        self.assertEqual(1, actual)

    def setUp(self):
        self.test_engine = create_engine(os.environ["LENDFLOW_TEST_DATABASE_URL"])
        self.addCleanup(self.test_engine.dispose)

        self.assertEqual("lendflow_test", self.test_engine.url.database)
        Base.metadata.create_all(self.test_engine)

    def delete_test_loan(self, loan_id):
        with Session(self.test_engine) as session:
            session.execute(delete(Payment).where(Payment.loan_id == loan_id))
            loan = session.get(Loan, loan_id)
            if loan is not None:
                session.delete(loan)
                session.commit()

    def test_save_and_get_loan(self):
        with patch("loan_repository.engine", self.test_engine):
            loan_id = save_loan(Decimal("100.00"), Decimal("5.1250"))
            self.addCleanup(self.delete_test_loan, loan_id)
            loan = get_loan(loan_id)
        self.assertIsNotNone(loan)
        self.assertEqual(Decimal("100.00"), loan.balance)
        self.assertEqual(Decimal("5.1250"), loan.annual_rate_pct)
        self.assertEqual(loan_id, loan.id)

    def test_get_deleted_loan(self):
        with patch("loan_repository.engine", self.test_engine):
            loan_id = save_loan(Decimal("100.00"), Decimal("5.1250"))
            self.addCleanup(self.delete_test_loan, loan_id)
            self.delete_test_loan(loan_id)

            loan = get_loan(loan_id)
        self.assertIsNone(loan)

    def test_create_and_get_loan_via_api(self):
        with patch("loan_repository.engine", self.test_engine):
            with TestClient(app) as client:
                response = client.post(
                    "/loans", json={"balance": "100.00", "annual_rate_pct": "5.1250"}
                )
                self.assertEqual(201, response.status_code)
                loan_id = response.json()["id"]

                self.addCleanup(self.delete_test_loan, loan_id)

                response2 = client.get(f"/loans/{loan_id}")
        self.assertEqual(200, response2.status_code)
        self.assertEqual(
            {"id": loan_id, "balance": "100.00", "annual_rate_pct": "5.1250"},
            response2.json(),
        )

    def test_record_payment(self):
        with patch("loan_repository.engine", self.test_engine):
            with TestClient(app) as client:
                response = client.post(
                    "/loans", json={"balance": "2000.00", "annual_rate_pct": "6"}
                )
                self.assertEqual(201, response.status_code)
                loan_id = response.json()["id"]
                self.addCleanup(self.delete_test_loan, loan_id)

                payment_id = record_payment(loan_id, Decimal("100.00"))

                response2 = client.get(f"/loans/{loan_id}")
                self.assertEqual(200, response2.status_code)
                new_balance = response2.json()["balance"]
                self.assertEqual("1910.00", new_balance)
                with Session(self.test_engine) as session:
                    payment = session.get(Payment, payment_id)
                self.assertIsNotNone(payment)
                self.assertEqual(loan_id, payment.loan_id)
                self.assertEqual(Decimal("100.00"), payment.amount)
                self.assertEqual(Decimal("10.00"), payment.interest_due)
                self.assertEqual(Decimal("90.00"), payment.principal_paid)
                self.assertEqual(Decimal("1910.00"), payment.remaining_balance)

    def test_record_payment_overpayment(self):
        with patch("loan_repository.engine", self.test_engine):
            with TestClient(app) as client:
                response = client.post(
                    "/loans", json={"balance": "2000.00", "annual_rate_pct": "6"}
                )
                self.assertEqual(201, response.status_code)
                loan_id = response.json()["id"]
                self.addCleanup(self.delete_test_loan, loan_id)

                with self.assertRaises(ValueError):
                    record_payment(loan_id, Decimal("3000.00"))

                with Session(self.test_engine) as session:
                    payments = session.scalars(
                        select(Payment).where(Payment.loan_id == loan_id)
                    ).all()
                self.assertEqual([], payments)

                response2 = client.get(f"/loans/{loan_id}")
                self.assertEqual(200, response2.status_code)
                new_balance = response2.json()["balance"]
                self.assertEqual("2000.00", new_balance)

    def test_record_payment_rollback(self):
        with patch("loan_repository.engine", self.test_engine):
            with TestClient(app) as client:
                response = client.post(
                    "/loans", json={"balance": "2000.00", "annual_rate_pct": "6"}
                )
                self.assertEqual(201, response.status_code)
                loan_id = response.json()["id"]
                self.addCleanup(self.delete_test_loan, loan_id)

                def fail_after_flush(session, flush_context):
                    for obj in session.new:
                        if isinstance(obj, Payment) and obj.loan_id == loan_id:
                            raise RuntimeError("Simulated payment failure")

                event.listen(Session, "after_flush", fail_after_flush)
                try:
                    with self.assertRaisesRegex(
                        RuntimeError, "Simulated payment failure"
                    ):
                        record_payment(loan_id, Decimal("100"))
                finally:
                    event.remove(Session, "after_flush", fail_after_flush)
                loan = get_loan(loan_id)
                self.assertIsNotNone(loan)
                self.assertEqual(Decimal("2000.00"), loan.balance)
                with Session(self.test_engine) as session:
                    payments = session.scalars(
                        select(Payment).where(Payment.loan_id == loan_id)
                    ).all()
                self.assertEqual([], payments)

    def test_payment_retry_keeps_balance_unchanged(self):
        with patch("loan_repository.engine", self.test_engine):
            with TestClient(app) as client:
                response = client.post(
                    "/loans", json={"balance": "2000.00", "annual_rate_pct": "6"}
                )
                self.assertEqual(201, response.status_code)
                loan_id = response.json()["id"]
                self.addCleanup(self.delete_test_loan, loan_id)

                response2 = client.post(
                    f"/loans/{loan_id}/payments",
                    json={"amount": "100.00", "request_id": "Test-Payment-001"},
                )
                self.assertEqual(201, response2.status_code)
                response3 = client.post(
                    f"/loans/{loan_id}/payments",
                    json={"amount": "100.00", "request_id": "Test-Payment-001"},
                )
                self.assertEqual(201, response3.status_code)
                self.assertEqual(response2.json()["id"], response3.json()["id"])

                response4 = client.get(f"/loans/{loan_id}")
                self.assertEqual(200, response4.status_code)
                self.assertEqual("1910.00", response4.json()["balance"])

                response5 = client.get(f"/loans/{loan_id}/payments")
                self.assertEqual(200, response5.status_code)
                self.assertEqual(1, response5.json()["total"])
                payments = response5.json()["items"]
                principal_paid = payments[0]["principal_paid"]
                self.assertEqual("90.00", principal_paid)
