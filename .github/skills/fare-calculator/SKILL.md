---
name: fare-calculator
description: Work out the sample fare for a flight from the route, the trip type and whether it is domestic. Use when changing fare rules or checking a quoted price.
---

# Fare calculator

Fares live in `backend/app/main.py`:

- Domestic base fare: INR 4,000. International base fare: INR 28,000.
- A small variation (0 to 1,000 INR, in steps of 250) comes from the search seed, so the same search gives the same price.
- Connecting flights are INR 1,000 cheaper than the base.

Measured across 36 sample searches (six domestic routes and six international routes on six dates):
- Non-stop domestic: INR 4,000 to 5,000
- Connecting domestic: INR 3,000 to 4,000
- Non-stop international: INR 28,000 to 29,000
- Connecting international: INR 27,000 to 28,000

To check a fare, run `uv run pytest -q` in `backend/`. The flow tests cover the booking path that shows the fare.
