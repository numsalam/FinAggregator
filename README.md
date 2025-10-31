# Fin Aggregator - Full Example (TrueLayer & Yodlee) with FastAPI + Docker Compose

This package adds a minimal FastAPI scaffold and Docker Compose so you can run a local dev environment.

## What is included
- TrueLayer & Yodlee client wrappers (`truelayer_client.py`, `yodlee_client.py`)
- Secure token helpers (`secure_store.py`)
- Token refresh orchestration sample (`refresh_tokens.py`)
- Consent persistence helper (`consent_service.py`)
- Minimal FastAPI app at `app/main.py` with `/link` and `/exchange` endpoints
- `Dockerfile` and `docker-compose.yml` to run the web app + Postgres + Redis
- `.env.example` showing required environment variables

## Quickstart (local dev)
1. Copy `.env.example` to `.env` and edit values as necessary. For Docker Compose, ensure `DEV_MASTER_KEY_B64` is set:
   ```bash
   # generate a dev master key (32 bytes) and set in .env
   python - <<'PY'
   import os, base64
   print(base64.b64encode(os.urandom(32)).decode())
   PY
   ```
   Then add `DEV_MASTER_KEY_B64=<the-value>` to your `.env`.

2. Build and run with Docker Compose:
   ```bash
   docker compose up --build
   ```
   The FastAPI app will be available at `http://localhost:8000`.

3. Endpoints:
   - `GET /health` — health check
   - `POST /link` — request body: `{ "user_id": "user123", "provider": "truelayer" }` returns an auth URL
   - `POST /exchange` — request body for TrueLayer exchange: `{ "user_id":"user123", "provider":"truelayer", "code":"<code_from_provider>" }` returns encrypted token blobs for demo

## Notes and Next steps
- The app demo **does not** persist tokens or consents to a real DB. Replace placeholders with your own DB logic.
- Use Vault or KMS in production to manage master keys; `DEV_MASTER_KEY_B64` is only for local testing.
- Replace provider sandbox/production credentials in `.env` before testing real accounts.
- Add Alembic migrations and SQLAlchemy models to persist consents and token metadata permanently.

## Security reminder
This repo is intended for authorized integrations only. Do not use it to access third-party apps without explicit permission. Always use provider sandboxes for testing.
