# Skyline Booking — instructions for Copilot

Stack: FastAPI 0.168, Python 3.13; React 19 + TypeScript + Vite. Package manager: uv, npm.

Layout: backend code in `backend/app/`, tests in `backend/tests/`, frontend in `frontend/src/`.
Spec Kit artefacts in `specs/`. Never edit `.specify/`.

The model sits behind `LLMClient` in `backend/app/llm.py`. Never call a provider SDK anywhere
else. In tests, override it with `FakeLLMClient` from `tests/conftest.py`. No test may make a
network call.

Note: `llm.py`, `config.py` and `tests/conftest.py` are the target layout from
`specs/001-flight-booking/plan.md`. Today the model call lives in `backend/app/main.py`. The
refactor is tracked in `tasks.md`.

Secrets come from `.env` via `Settings` in `backend/app/config.py`. Never write a key, token or
password into any file. Never log request bodies or user text.

Run tests with `cd backend && python -m pytest -q`. Lint with `ruff check . && ruff format --check .`.
Both must pass before a task is ticked in `tasks.md`.

The system prompt lives in `backend/app/prompts/system.md`. Change it there, not in code.

Do not add dependencies without recording the reason in `specs/*/plan.md`.

When unsure about a requirement, read `prd.md`. It wins over anything in chat.
