# Skyline Booking

Skyline Booking helps a traveller who wants to try a sample flight booking do one booking from start to finish in chat. They type their name, cities, travel date and, for international trips, a passport number. The app uses an OpenRouter model to resolve the city and date text the user types, and they get a sample QR payment and a ticket with a 6-character PNR. It is done when a user reaches a ticket with a PNR in under three minutes, with no errors.

![screenshot](docs/screenshot.png)

## Run it in ten minutes

1. `git clone … && cd flight-ticket-booking`
2. `cp .env.example .env` and put your `OPENROUTER_API_KEY` in it
3. `cd backend && uv sync`
4. `uv run uvicorn app.main:app --port 8010` (backend on :8010)
5. `cd frontend && npm install && npm run dev` (frontend on :5999 or next available port)
6. Try: open the URL Vite prints and type your name

Without a key the app starts and shows "model not configured" on the main action.

## Configuration

| Variable | Default | Meaning |
|---|---|---|
| `OPENROUTER_API_KEY` | none | Model key. Never commit it. |
| `OPENROUTER_MODEL` | `openai/gpt-4o-mini` | Model name passed to the provider |

## Quality gates

`cd backend && uv run pytest -q && uv run ruff check .` — the suite runs offline; the model is mocked. CI runs the same on every push.

## How the course tools were used

| Tool | Where | Evidence |
|---|---|---|
| Spec Kit | `.specify/memory/constitution.md`, `specs/001-flight-booking/` | commits `89f2a81`…`d90a250`, one per stage |
| Skill | `.github/skills/add-feature/SKILL.md` | `evidence/skill-used.md` |
| Hooks | `.github/hooks/01…04-*.json` | `evidence/hooks-firing.md` |
| MCP | `.vscode/mcp.json` → `fetch-docs` | `evidence/mcp-proof.md` |
| Copilot | `.github/copilot-instructions.md`, `.github/prompts/` | — |

## What it does not do

- User accounts and login
- Real payments and payment providers
- Saved bookings, a database, or booking history
- Live airline data. Flights are generated sample data.
- Live airport or flight schedules. The model supplies only the city, country and airport code.
- Cancelling or changing a booking
- Sending tickets by email or SMS
- Checking passport numbers against real issuing rules
- Languages other than English
- Opening hours from public pages

## Notice

Text marked ✦ was produced by a language model. This is a sample booking app for demonstration purposes. No real payments are taken and no real flights are booked.
