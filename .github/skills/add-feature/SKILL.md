---
name: add-feature
description: Add one feature to Skyline Booking the way this repo does it — spec section first, test first, behind the protocol, suite green, README updated.
---

# Add a feature to Skyline Booking

Use this when asked to add or change a feature. Follow the steps in order. Do not skip
the test step because the change "is small".

1. **Find the requirement.** Open `prd.md` and `specs/*/spec.md`. Quote the FR number
   this feature satisfies. If there is none, stop and say so; do not invent scope.
2. **Write the test first** in `backend/tests/`. Use `FakeLLMClient` from `conftest.py`
   for anything that touches the model. Run it and confirm it fails.
3. **Implement behind the protocol.** Model calls go through `LLMClient`, storage through
   `<Thing>Repository`. Routers stay thin.
4. **Run the suite and lint:** `cd backend && python -m pytest -q && ruff check .`.
5. **Update `README.md`** if the feature changes how someone runs or uses the app.
6. **Report** in five lines: FR satisfied, files changed, tests added, anything left out.

Never edit `.specify/`, `prd.md`, or `prompts/system.md` as part of a feature. Those
change only by a separate, explicit request.
