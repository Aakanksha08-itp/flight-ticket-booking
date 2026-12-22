---
name: fare-calculator
description: Work out the sample fare for a flight from the route, the trip type and whether it is domestic. Use when changing fare rules or checking a quoted price.
---

# Fare calculator

Fares live in `backend/app/main.py`:

- Domestic base fare: INR 4,000. International base fare: INR 28,000.
- Connecting flights are INR 1,000 cheaper than the base, so a connecting domestic fare is INR 3,250 to INR 4,000 in practice.
- A non-stop international fare is INR 28,500 to INR 28,750, and a connecting international fare is INR 27,250 to INR 27,750.
- A small variation (0 to 1,000 INR, in steps of 250) comes from the search seed, so the same search gives the same price.

To check a fare, run `uv run pytest -q` in `backend/`. The flow tests cover the booking path that shows the fare.
