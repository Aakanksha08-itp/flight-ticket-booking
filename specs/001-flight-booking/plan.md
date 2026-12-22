# Implementation Plan: Skyline Booking Chatbot

**Branch**: `001-flight-booking` | **Date**: 2026-12-22 | **Spec**: [spec.md](./spec.md)

## Summary

A chatbot that books a sample flight in one conversation. The browser holds the conversation
state and sends it with each request; the backend stores nothing. The model (OpenRouter) only
resolves the user's city and date text; flights, fares, PNRs and the QR payload come from code.

## Technical Context

**Language/Version**: Python 3.13 (backend), TypeScript 5 (frontend)

**Primary Dependencies**: FastAPI, uvicorn, httpx, python-dotenv, qrcode (backend); React, Vite,
TypeScript, oxlint (frontend)

**Storage**: none on the server. The browser holds the conversation state.

**Testing**: pytest (backend, model mocked); oxlint and `tsc` + `vite build` (frontend)

**Target Platform**: local development (macOS/Linux); CI on GitHub Actions

**Project Type**: web service (FastAPI) + single-page app (React)

**Performance Goals**: a booking completes in under three minutes; each model call is one short
JSON reply (max 60 tokens)

**Constraints**: no database, no auth, no streaming; the model is behind `LLMClient`; secrets stay
in the root `.env`

**Scale/Scope**: one user, one job, one happy path; ten supported flows; sample data only

## Constitution Check

*GATE: Must pass before Phase 0 research. Re-check after Phase 1 design.*

- **I. Boundaries**: PASS. Layout matches `prd.md` section 5 (`backend/app/`, `backend/tests/`,
  `frontend/`). The model sits behind `LLMClient` with one implementation, `OpenRouterClient`.
  Retrieval and persistence have no implementation in v1, so no `Retriever`/`Repository` yet.
- **II. Secrets and personal data**: PASS. Keys are read from the root `.env` and never reach the
  client or logs. Names, passport numbers and free text are never logged or sent to the model.
- **III. Quality gates**: PASS. Tests mock the model; ruff, tsc and oxlint are clean; CI runs all
  gates and must be green.
- **IV. Deliberate dependencies**: PASS. The stack is fixed by `prd.md` section 10; additions are
  recorded below.
- **V. Scope is prd.md**: PASS. Sections 6 and 12 are the release; 4 is out of scope; 13 is later.
- **VI. Numbers come from code**: PASS. Flights, fares, times, PNRs and the QR payload come from
  code; the model only resolves text, validated in code.

No violations. Complexity Tracking is not needed.

## Project Structure

### Documentation (this feature)

```text
specs/001-flight-booking/
├── plan.md              # This file
├── research.md          # Phase 0 output
├── data-model.md        # Phase 1 output
├── quickstart.md        # Phase 1 output
├── contracts/           # Phase 1 output
│   └── api.md
└── tasks.md             # Phase 2 output (/speckit-tasks)
```

### Source Code (repository root)

```text
backend/
├── app/
│   ├── config.py        # Settings(BaseSettings): openrouter_api_key, model, log_level,
│   │                    #   cors_origins; env_file ".env"
│   ├── logging.py       # structured logging; middleware assigns X-Request-ID and logs
│   │                    #   method, path, status, duration_ms, request_id; never logs bodies
│   ├── errors.py        # ApiError(code, message, status) + handlers rendering the envelope
│   ├── schemas.py       # request/response models from prd.md section 7
│   ├── llm.py           # SYSTEM_PROMPT from prompts/system.md; LLMClient(Protocol) with
│   │                    #   async generate(...); OpenRouterClient; raises ApiError(429,
│   │                    #   RATE_LIMITED) on 429 and ApiError(503, LLM_NOT_CONFIGURED) with no
│   │                    #   key; factory lets the app start without a key
│   ├── prompts/
│   │   └── system.md
│   ├── routers/         # thin: validate, call the protocol via Depends, return schemas
│   │   ├── chat.py
│   │   └── health.py
│   └── main.py          # create_app(): middleware, CORS, handlers, routers under /api
├── tests/
│   ├── test_chat.py     # happy path, 422, 429 and 503 envelopes; LLMClient overridden
│   ├── test_health.py
│   └── test_errors.py
└── pyproject.toml       # deps; dev: pytest, httpx, ruff; [tool.ruff] line-length 100,
                         #   select E,F,I,B,UP; [tool.pytest.ini_options] asyncio_mode = "auto"

frontend/
├── src/
│   ├── App.tsx          # chat page: bubbles, input, send button
│   ├── api.ts           # POST /api/chat
│   ├── types.ts         # request/response types
│   └── styles.css       # plain CSS, dark theme
├── index.html
├── vite.config.ts       # proxy /api to the backend
└── package.json

.github/workflows/ci.yml # backend: ruff + pytest; frontend: oxlint + build
README.md                # overview, configuration table, run modes, quality gates
```

**Structure Decision**: web application (backend + frontend). The backend is split into small
modules (`config`, `logging`, `errors`, `schemas`, `llm`, `routers`) with a `create_app()`
factory, as fixed by the plan input. The frontend is a single React page.

## Current state vs target

The code today is a single `backend/app/main.py` with a module-level `app`, inline schemas,
inline error handling and a module-level `LLMClient`/`OpenRouterClient`. The plan above is the
target layout. The refactor into `config.py`, `logging.py`, `errors.py`, `schemas.py`, `llm.py`
and `routers/` is tracked in `tasks.md`.

## Dependency decisions

- `ruff` (dev): style and lint in CI, as constitution principle III requires.
- `mcp-server-fetch` (run with `uvx`, not a project dependency): the Fetch MCP server in
  `.vscode/mcp.json`.

## Run decisions

- Backend port 8010; frontend dev port 5999 (5173 and 5174 are used by other projects here).
  Vite proxies `/api` to 8010.
- The backend reads `.env` once at startup, so restart it after changing the key.

## Hook decisions

- Hooks use the Copilot format with `preToolUse` and `agentStop`. Tool names are matched by
  substring because VS Code sends names such as `create_file` and `run_in_terminal`.
- The tests-on-stop hook uses `stop_hook_active` so it blocks once and then lets the turn end.
