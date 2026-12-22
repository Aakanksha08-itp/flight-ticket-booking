# Quickstart

## Prerequisites

- Python 3.13 and `uv`
- Node 20+ and `npm`
- An OpenRouter key in the root `.env` (`OPENROUTER_API_KEY=...`)

## Run

1. Backend (port 8010):

   ```bash
   cd backend
   uv sync
   uv run uvicorn app.main:app --port 8010
   ```

2. Frontend (port 5999 here; Vite picks another port if busy):

   ```bash
   cd frontend
   npm install
   npm run dev
   ```

3. Open the URL Vite prints and follow the conversation in `prd.md` section 12.

## Validate

- Backend tests: `cd backend && uv run pytest -q` (model mocked; no network).
- Lint and build: `cd backend && uv run ruff check . && uv run ruff format --check .` and
  `cd frontend && npm run lint && npm run build`.
- Health: `curl localhost:8010/api/health` returns `{"status": "ok", ...}`.

## Expected outcomes

- A domestic booking reaches a ticket with a 6-character PNR.
- An international booking asks for a passport number before showing flights.
- A model failure keeps the user's text and the current step.
