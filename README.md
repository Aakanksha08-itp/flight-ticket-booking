# Skyline Booking: Flight Ticket Booking Chatbot

A chatbot that asks for your name, departure city, destination and travel date, then shows sample flights, a sample payment QR code, and a ticket with a PNR.

- **Frontend:** React + TypeScript + Vite, plain CSS (dark theme), in `frontend/`
- **Backend:** Python 3.13 + FastAPI + uvicorn, managed with `uv`, in `backend/`
- **AI:** OpenRouter, used only to turn free text into a city or date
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

Open the URL Vite prints (default http://localhost:5173). Vite proxies `/api` to `http://127.0.0.1:8010`. If you change the backend port, update `frontend/vite.config.ts` too.

### 4. Run the tests

```bash
cd backend
uv run pytest
```

## Conversation flow

1. Name
2. Departure city, then destination city
3. Travel date
4. Domestic or international? International routes ask for a passport number.
5. Non-stop, connecting, or either. Total travel time is shown for each option.
6. Pick a flight by number, then confirm the booking.
7. Scan the sample QR code, then reply `yes` to get the PNR and ticket.

Supported cities: Delhi, Mumbai, Bengaluru, Chennai, Kolkata, Hyderabad, Dubai, Singapore, London, New York.
