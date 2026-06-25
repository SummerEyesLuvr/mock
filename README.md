# QueueStorm Ticket Sorter — Backend

A FastAPI service that classifies customer support messages for a digital finance company.

## Endpoints

| Method | Path | Description |
|--------|------|-------------|
| GET | `/health` | Health check |
| POST | `/sort-ticket` | Classify a CRM ticket |

## Local Setup

```bash
pip install -r requirements.txt
export ANTHROPIC_API_KEY=sk-ant-...
uvicorn main:app --host 0.0.0.0 --port 8000
```

Test it:
```bash
curl http://localhost:8000/health

curl -X POST http://localhost:8000/sort-ticket \
  -H "Content-Type: application/json" \
  -d '{"ticket_id":"T-001","channel":"app","message":"I sent 5000 taka to a wrong number this morning, please help me get it back"}'
```

## Deploy to Railway (recommended — free tier, HTTPS out of the box)

1. Push this repo to GitHub (public)
2. Go to https://railway.app → New Project → Deploy from GitHub
3. Add environment variable: `ANTHROPIC_API_KEY = sk-ant-...`
4. Railway auto-detects Python and serves it — copy the HTTPS URL for the submission form

## Deploy to Vercel (alternative)

Add a `vercel.json`:
```json
{
  "builds": [{ "src": "main.py", "use": "@vercel/python" }],
  "routes": [{ "src": "/(.*)", "dest": "main.py" }]
}
```
Then `vercel deploy`.

## Replication / Runbook

1. Clone the repo
2. `pip install -r requirements.txt`
3. Set `ANTHROPIC_API_KEY` as an environment variable (never commit it)
4. `uvicorn main:app --host 0.0.0.0 --port 8000`

No GPU needed. No secrets in the repository.
