# Skyline Booking: Flight Ticket Booking Chatbot

A chatbot that asks for your name, departure city, destination and travel date, then shows sample flights, a sample payment QR code, and a ticket with a PNR. Any real city works.

- **Frontend:** React + TypeScript + Vite, plain CSS (dark theme), in `frontend/`
- **Backend:** Python 3.13 + FastAPI + uvicorn, managed with `uv`, in `backend/`
- **AI:** OpenRouter, used only to turn free text into a city (name, country and airport code) or a travel date. Flights, fares and the domestic check come from code.
- **Data:** sample flights generated in code. No database, no login, no real payment.

The browser keeps the conversation and sends it back with every message. The backend stores nothing.

## Setup

### 1. Add your OpenRouter key

Copy the template and paste your key after `OPENROUTER_API_KEY=`:

```bash
cp .env.example .env
```

`.env` lives at the project root and is gitignored, so the key is never committed.

### 2. Start the backend (port 8010)

```bash
cd backend
uv sync
uv run uvicorn app.main:app --port 8010
```

### 3. Start the frontend

In a second terminal:

```bash
cd frontend
npm install
npm run dev
```

Open the URL Vite prints (default http://localhost:5173; Vite picks another port if that one is busy). Vite proxies `/api` to `http://127.0.0.1:8010`. If you change the backend port, update `frontend/vite.config.ts` too.

After changing `.env`, restart the backend. It reads the key once, at startup.

### 4. Run the checks

```bash
cd backend
uv run ruff check . && uv run ruff format --check . && uv run pytest -q

cd ../frontend
npm run lint && npm run build
```

## Conversation flow

1. Name
2. Departure city, then destination city (any real city; the model resolves the name)
3. Travel date
4. Domestic or international? International routes ask for a passport number.
5. Non-stop, connecting, or either. Total travel time is shown for each option.
6. Pick a flight by number, then confirm the booking.
7. Scan the sample QR code, then reply `yes` to get the PNR and ticket.

Domestic means both cities are in the same country. Connecting flights stop in one of a few major hubs (for example Dubai or Singapore).
