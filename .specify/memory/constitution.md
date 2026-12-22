<!--
SYNC IMPACT REPORT (temporary; remove before committing)
- Version change: template (unversioned) -> 1.0.0
- Principles: all template placeholders replaced by six principles (I to VI)
- Added sections: Governance
- Removed sections: template SECTION_2 and SECTION_3 placeholders (not in the requested structure)
- Deferred TODOs: none. Ratification and amendment dates set to 2026-12-22 as requested.
- Gaps to close: ruff is not yet a dependency; oxlint is not yet in CI (see principle III).
-->

# Skyline Booking Constitution

**Version**: 1.0.0 | **Ratified**: 2026-12-22 | **Last Amended**: 2026-12-22

## Core Principles

### I. Boundaries

The code MUST follow the layout in `prd.md` section 5: the FastAPI backend lives in `backend/app/`,
tests in `backend/tests/`, and the React + TypeScript + Vite frontend in `frontend/`. The model call
MUST sit behind an `LLMClient` protocol with one implementation, `OpenRouterClient`. Retrieval and
persistence have no implementation in version 1, but when they are added they MUST sit behind
`Retriever` and `<Thing>Repository` protocols with one implementation each. New code MUST be written
against the protocol, not the concrete implementation.

### II. Secrets and personal data

API keys MUST be read from the root `.env` file by a settings module and MUST NOT reach the browser,
the logs, or any committed file. The name, passport number and free text typed by users MUST NOT be
logged, and the name and passport number MUST NOT be sent to the model. Passport numbers MUST NOT be
written to any file; the `preToolUse` guard in `.github/hooks/` enforces this for tool writes. Test
data MUST be invented, never real personal data.

### III. Quality gates are the definition of done

Every task MUST add or update tests for the behaviour it changes. Tests MUST mock the model, so no test
calls OpenRouter. `ruff` and `tsc` MUST be clean, and `oxlint` MUST be clean once it is wired into
CI. CI MUST run all gates and MUST be green before a task is done. A failing gate blocks the next task.

### IV. Deliberate dependencies

The stack is fixed by `prd.md` section 10: FastAPI, uvicorn, httpx, python-dotenv and qrcode for the
backend; pytest for tests; React, Vite, TypeScript and oxlint for the frontend. Any new dependency
MUST be recorded in `specs/001-flight-booking/plan.md` with the reason it is needed, and MUST NOT be
added without that record.

### V. Scope is prd.md

Sections 6 (functional requirements) and 12 (acceptance walkthrough) of `prd.md` define the release.
Section 4 lists what is out of scope and MUST NOT be built. Section 13 lists what is later and MUST
NOT be built in this release. Features that are not in `prd.md` MUST NOT be added; a change to scope
starts with an edit to `prd.md`.

### VI. The model reads text, code decides

The model MUST only turn the user's city or date text into a value. Flights, fares, travel times, PNRs
and the QR payload MUST come from code, never from the model. Model output MUST be validated in code
before it is used, and any output that fails validation MUST be treated as not understood.

## Governance

`prd.md` takes precedence over this constitution when the two conflict. Either document changes only
by editing the file itself, and the version and amendment date MUST be updated with each change.
