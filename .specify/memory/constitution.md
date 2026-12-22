<!--
SYNC IMPACT REPORT (temporary; remove before committing)
- Version change: 1.1.0 -> 1.0.0 (reset to 1.0.0 per explicit instruction; the six
  principles are rewritten to the template wording).
- Modified principles: all six rewritten.
  - VI "The model reads text, code decides" -> "Numbers come from code, never from the model".
- Added sections: none.
- Removed sections: none.
- Deferred TODOs: none.
- Note: principle II says keys are read "by a settings module"; the app currently reads
  .env directly in backend/app/main.py. The rule governs future code.
-->

# Skyline Booking Constitution

**Version**: 1.0.0 | **Ratified**: 2026-12-22 | **Last Amended**: 2026-12-22

## Core Principles

### I. Boundaries

The code MUST follow the layout in `prd.md` section 5: the FastAPI backend lives in
`backend/app/`, tests in `backend/tests/`, and the React + TypeScript + Vite frontend in
`frontend/`. The model, retrieval and storage MUST sit behind small protocols (`LLMClient`,
`Retriever`, `<Thing>Repository`) with one implementation each, and code MUST be written
against the protocol, not the concrete implementation.

### II. Secrets and personal data

API keys MUST be read from the root `.env` file by a settings module and MUST NOT reach the
client or the logs. Names, passport numbers and free text typed by users MUST NOT be logged,
and the name and passport number MUST NOT be sent to the model. Test data MUST be invented,
never real personal data.

### III. Quality gates are the definition of done

Every task MUST add or update tests for the behaviour it changes. Tests MUST mock the model,
so no test calls OpenRouter. `ruff`, `tsc` and `oxlint` MUST be clean, and CI MUST run all
gates and be green before a task is done. A failing gate blocks the next task.

### IV. Deliberate dependencies

The stack is fixed by `prd.md` section 10. Any new dependency MUST be recorded in
`specs/001-flight-booking/plan.md` with the reason it is needed, and MUST NOT be added
without that record.

### V. Scope is prd.md

Sections 6 (functional requirements) and 12 (acceptance walkthrough) of `prd.md` define the
release. Section 4 lists what is out of scope and MUST NOT be built. Section 13 lists what is
later and MUST NOT be built in this release. Features that are not in `prd.md` MUST NOT be
added.

### VI. Numbers come from code, never from the model

Flights, fares, travel times, PNRs and the QR payload MUST come from code, never from the
model. The model MUST only resolve the user's text into a value (a city, its country and
airport code, or a travel date), and that value MUST be validated in code before it is used.

## Governance

`prd.md` wins over this constitution when the two conflict. Either document changes only by
editing the file itself.
