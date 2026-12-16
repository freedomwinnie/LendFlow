# LendFlow

[![Tests](https://github.com/freedomwinnie/LendFlow/actions/workflows/tests.yml/badge.svg)](https://github.com/freedomwinnie/LendFlow/actions/workflows/tests.yml)

LendFlow is a Python backend for a simplified loan servicing workflow. Its FastAPI endpoints create loans, record payments, and return paginated payment history. It uses fictitious data and a simplified monthly interest calculation.

[View the portfolio demo](https://freedomwinnie.github.io/LendFlow/) for an interactive walkthrough of a payment retry. The walkthrough runs in the browser with sample data. Run the API locally to try the real endpoints and PostgreSQL database.

## Quick start

Install Docker with Compose v2. In PowerShell, clone the repository and create the local configuration file:

```powershell
git clone https://github.com/freedomwinnie/LendFlow.git
cd LendFlow
Copy-Item .env.example .env
```

On a fresh setup, the template values work for local development. If you choose a different password, update `POSTGRES_PASSWORD` and the password in all four database URLs in `.env`. Use a URL-safe password or URL-encode it in the URLs. Keep `.env` local.

Create the shared network and named volume once. If they already exist for this project, skip these two commands.

```powershell
docker network create lendflow-network
docker volume create lendflow-pgdata
```

Build and start the stack:

```powershell
docker compose up -d --build
docker compose ps -a
```

Compose waits for PostgreSQL to pass its health check, then runs Alembic. The `migrate` service exits with code `0` when migrations finish, and the `api` service starts. Open [Swagger UI](http://127.0.0.1:8000/docs) or check [the health endpoint](http://127.0.0.1:8000/health) for `{"status":"ok"}`.

To stop the stack, run `docker compose stop`. PostgreSQL data is stored in the `lendflow-pgdata` volume.

## Try a payment

Use **Try it out** in Swagger UI:

1. Call `POST /loans` with `{"balance":"2000.00","annual_rate_pct":"6"}` and copy the returned loan ID.
2. Call `POST /loans/{loan_id}/payments` with `{"amount":"100.00","request_id":"demo-payment-001"}`. The API returns a payment ID.
3. Repeat the same payment request. It returns the same ID. Reuse that request ID with `"amount":"120.00"` to see a `409 Conflict`.
4. Call `GET /loans/{loan_id}` to see a balance of `1910.00`. Call `GET /loans/{loan_id}/payments` to see one payment, with `10.00` in interest and `90.00` applied to principal.

## Run tests

With the Compose stack running and the template's default database user, create the separate test database once per data volume. If `lendflow_test` already exists, skip `createdb`.

```powershell
docker compose exec db createdb -U lendflow lendflow_test
docker compose run --rm test
```

The `test` service applies migrations to `lendflow_test`, then runs `unittest`. It uses the Python image built during startup. After changing application code or tests, run `docker compose build api` before rerunning the test service.

GitHub Actions runs the suite on every push using a fresh PostgreSQL 18 service. See [test runs](https://github.com/freedomwinnie/LendFlow/actions/workflows/tests.yml) for migration and test logs.

## Design notes

- **Idempotent retries.** The payment API requires a `request_id`. The same loan, request ID, and amount return the original payment ID. PostgreSQL enforces uniqueness on `(loan_id, request_id)`.
- **Atomic balance updates.** A PostgreSQL row lock serializes payments on the same loan. The balance update and payment insert commit together. The suite includes a rollback test that injects an error after the write.
- **Money and history.** Python `Decimal` handles monetary calculations. PostgreSQL stores fixed-precision amounts, and payment history supports `limit` and `offset` with a total count.

**Stack:** Python 3.13, FastAPI, SQLAlchemy, PostgreSQL 18, Alembic, Docker Compose, and GitHub Actions.
