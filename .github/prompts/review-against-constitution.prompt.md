---
description: Review the current changes against the constitution and the project instructions.
agent: ask
---

Review the current changes against `.specify/memory/constitution.md` and `.github/copilot-instructions.md`.

Check that:
- The backend stays in `backend/app/` and tests in `backend/tests/`.
- No secrets, API keys, or passport numbers appear in any file.
- The model is only called through the `LLMClient` protocol (`OpenRouterClient`), and every test mocks it.
- Cities are resolved by the model and validated in code; domestic is decided by comparing countries in code.
- The backend stores no state between requests.
- Every change adds or updates a test, and ruff and the frontend build pass.

List each violation with its file path and line, then propose the smallest fix. Say so if none were found.
