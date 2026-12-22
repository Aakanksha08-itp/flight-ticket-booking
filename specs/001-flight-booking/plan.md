# Plan

## Build order
1. Backend conversation flow in `backend/app/main.py`, one endpoint `POST /api/chat`, plus `GET /api/health` and the error envelope.
2. Model behind `LLMClient`; `OpenRouterClient` is the one implementation. Prompt in `backend/app/prompts/system.md`.
3. React chat page in `frontend/src/`.
4. Tests in `backend/tests/` (flow, API, LLM client, hooks). The model is always mocked.
5. Hooks in `.github/hooks/`: secret guard, bouncer, tests on stop, passport guard.
6. CI in `.github/workflows/ci.yml`: ruff, pytest, oxlint, build.

## Dependency decisions
- `ruff` (dev): added so style and lint are checked in CI, as the constitution (principle III) requires.
- `mcp-server-fetch` (run with `uvx`, not a project dependency): the Fetch MCP server in `.vscode/mcp.json`, as the brief requires.

## Hook decisions
- Hooks use the Copilot format with `preToolUse` and `agentStop`. Tool names are matched by substring because VS Code sends names such as `create_file` and `run_in_terminal`.
- The tests-on-stop hook uses `stop_hook_active` so it blocks once and then lets the turn end.
