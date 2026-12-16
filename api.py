from fastapi import FastAPI, Query, HTTPException, Path
from decimal import Decimal
from loan import monthly_interest
from pydantic import BaseModel, Field, ConfigDict, field_validator
from payment_rules import payment_summary
from loan_repository import (
    save_loan,
    get_loan,
    record_payment,
    LoanNotFoundError,
    get_loan_payments,
    PaymentRequestConflictError,
)
from datetime import datetime

app = FastAPI()


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


class MonthlyInterestResponse(BaseModel):
    interest: Decimal = Field(ge=0)


@app.get("/monthly-interest", response_model=MonthlyInterestResponse)
def get_monthly_interest(
    balance: Decimal = Query(ge=0),
    annual_rate_pct: Decimal = Query(ge=0),
) -> dict[str, Decimal]:
    interest = monthly_interest(balance, annual_rate_pct)

    return {"interest": interest}


class PaymentSummaryRequest(BaseModel):
    balance: Decimal = Field(ge=0)
    annual_rate_pct: Decimal = Field(ge=0)
    payment: Decimal = Field(ge=0)


class PaymentSummaryResponse(BaseModel):
    interest_due: Decimal = Field(ge=0)
    principal_paid: Decimal = Field(ge=0)
    remaining_balance: Decimal = Field(ge=0)


@app.post("/payment-summary", response_model=PaymentSummaryResponse)
def post_payment_summary(data: PaymentSummaryRequest) -> dict[str, Decimal]:
    try:
        return payment_summary(data.balance, data.annual_rate_pct, data.payment)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc))


class LoanCreateRequest(BaseModel):
    balance: Decimal = Field(ge=0, max_digits=18, decimal_places=2)
    annual_rate_pct: Decimal = Field(ge=0, max_digits=9, decimal_places=4)


class LoanCreatedResponse(BaseModel):
    id: int = Field(gt=0)


@app.post("/loans", response_model=LoanCreatedResponse, status_code=201)
def post_loan(data: LoanCreateRequest) -> dict[str, int]:
    loan_id = save_loan(data.balance, data.annual_rate_pct)
    return {"id": loan_id}


class LoanResponse(BaseModel):
    id: int = Field(gt=0)
    balance: Decimal = Field(ge=0)
    annual_rate_pct: Decimal = Field(ge=0)
    model_config = ConfigDict(from_attributes=True)


@app.get("/loans/{loan_id}", response_model=LoanResponse)
def get_loan_by_id(loan_id: int = Path(gt=0)) -> LoanResponse:
    loan = get_loan(loan_id)
    if loan is None:
        raise HTTPException(404, "Loan not found")
    else:
        return LoanResponse.model_validate(loan)


class PaymentCreateRequest(BaseModel):
    amount: Decimal = Field(gt=0, max_digits=18, decimal_places=2)
    request_id: str = Field(min_length=1, max_length=64)

    @field_validator("request_id")
    @classmethod
    def validate_request_id(cls, value: str) -> str:
        if value.strip() == "" or value.strip() != value:
            raise ValueError("request id is empty or contains empty space")
        return value


class PaymentCreateResponse(BaseModel):
    id: int = Field(gt=0)


@app.post(
    "/loans/{loan_id}/payments", response_model=PaymentCreateResponse, status_code=201
)
def pay_loan_by_id(
    data: PaymentCreateRequest, loan_id: int = Path(gt=0)
) -> dict[str, int]:
    try:
        payment_id = record_payment(loan_id, data.amount, request_id=data.request_id)
    except LoanNotFoundError as exc:
        raise HTTPException(status_code=404, detail=str(exc))
    except PaymentRequestConflictError as exc:
        raise HTTPException(status_code=409, detail=str(exc))
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc))

    return {"id": payment_id}


class PaymentResponse(BaseModel):
    id: int = Field(gt=0)
    loan_id: int = Field(gt=0)
    amount: Decimal = Field(gt=0)
    interest_due: Decimal = Field(ge=0)
    principal_paid: Decimal = Field(ge=0)
    remaining_balance: Decimal = Field(ge=0)
    created_at: datetime | None
    model_config = ConfigDict(from_attributes=True)


class PaymentHistoryResponse(BaseModel):
    total: int = Field(ge=0)
    limit: int = Field(ge=1, le=100)
    offset: int = Field(ge=0)
    items: list[PaymentResponse]


@app.get("/loans/{loan_id}/payments", response_model=PaymentHistoryResponse)
def get_payment_by_loan_id(
    loan_id: int = Path(gt=0),
    limit: int = Query(default=20, ge=1, le=100),
    offset: int = Query(default=0, ge=0),
) -> PaymentHistoryResponse:
    try:
        payments, total = get_loan_payments(loan_id, limit=limit, offset=offset)
        payment_History = PaymentHistoryResponse(
            total=total, limit=limit, offset=offset, items=payments
        )
    except LoanNotFoundError as exc:
        raise HTTPException(status_code=404, detail=str(exc))
    return payment_History
