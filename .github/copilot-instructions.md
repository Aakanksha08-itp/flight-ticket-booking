# Project instructions

Skyline Booking is a flight ticket booking chatbot.

## Layout
- Backend: Python 3.13, FastAPI, managed with `uv`, in `backend/app/`. Tests in `backend/tests/`.
- Frontend: React, TypeScript, Vite, plain CSS, in `frontend/`.
- Specs: `prd.md` (the product) and `specs/001-flight-booking/` (the spec, plan and tasks).

## Rules
- The model sits behind the `LLMClient` protocol. Code calls `OpenRouterClient` only through it.
- The browser keeps the conversation state. The backend stores nothing.
- The model resolves a city (name, country, airport code) or a date. Flights, fares, PNRs and QR payloads come from code.
- Domestic means both cities are in the same country, decided in code.
- Every change adds or updates a test. Tests mock the model. Never call OpenRouter from a test.
- Never read, print or commit the OpenRouter key. It lives in the root `.env`.
- Never write passport numbers, API keys or tokens to a file. The `preToolUse` hooks in `.github/hooks/` deny such writes.
- Passport numbers are one letter followed by seven digits.

## Before you finish
- `cd backend && uv run ruff check . && uv run ruff format --check . && uv run pytest -q`
- `cd frontend && npm run lint && npm run build`
