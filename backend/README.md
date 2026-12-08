# Nqobile Lusito Services — Python backend

FastAPI backend for administrator authentication, customer enquiries, order records and PayFast hosted checkout.

## Local run
1. Python 3.11+
2. `python -m venv .venv` and activate it.
3. `pip install -r requirements.txt`
4. Copy `.env.example` to `.env` and set a unique `JWT_SECRET`, admin email and strong password.
5. Load environment variables into your shell or deployment environment.
6. Create the first administrator: `python create_admin.py`
7. Start: `uvicorn main:app --host 0.0.0.0 --port 8000`

Interactive API documentation: `/docs`.

## Deploy
Deploy this folder as a Python web service (for example Render). Set all environment variables in the hosting dashboard. Use a managed PostgreSQL database and set `DATABASE_URL` to its connection string. Configure `CORS_ORIGINS` to the exact website origin.

## PayFast activation
Create/verify a PayFast merchant account, then set the merchant ID/key and the return, cancel and notify URLs. Register the notify URL in the PayFast account. Test in the PayFast sandbox before going live. The backend only marks an order paid after PayFast's server validation succeeds. Never put merchant secrets in browser JavaScript or commit a real `.env` file.

## Security notes
- Admin access uses expiring bearer tokens and hashed passwords.
- Create the first administrator from the server environment; no public admin registration endpoint exists.
- HTTPS is required in production.
- Use a managed persistent database; local SQLite is for development only.
- Add rate limiting, backups, monitoring, and privacy/terms pages before public launch.
- The static GitHub Pages site cannot host this Python service; deploy the API separately and point the website integration to its URL.
