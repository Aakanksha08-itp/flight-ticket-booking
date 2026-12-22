# Skyline Booking — PRD

> **Skyline Booking** helps **a traveller who wants to try a sample flight booking** do **one booking from start to finish in chat**. They **type their name, cities, travel date and, for international trips, a passport number**, the app **uses an OpenRouter model to resolve the city and date text the user types**, and they get **a sample QR payment and a ticket with a 6-character PNR**. It is done when **a user reaches a ticket with a PNR in under three minutes, with no errors**.

## 1. One paragraph

Skyline Booking helps a traveller who wants to try a sample flight booking do one booking from start to finish in chat. They type their name, cities, travel date and, for international trips, a passport number. The app uses an OpenRouter model to resolve the city and date text the user types, and they get a sample QR payment and a ticket with a 6-character PNR. It is done when a user reaches a ticket with a PNR in under three minutes, with no errors.

## 2. User

A traveller who wants to see how a flight booking works. They know their cities and travel date. They do not know the booking steps, and they do not expect real payment.

## 3. Happy path (this is the demo)

1. The user types their full name, then the departure city and the destination city, then the travel date.
2. The app repeats the parsed date, for example `Travel date set to 2027-01-15`, then asks whether the trip is domestic. An international route also asks for a passport number.
3. The user answers non-stop, connecting or either. The app lists the matching flights with airline, departure time, total travel time and route.
4. The user picks a flight, then confirms the booking. The app shows a sample QR code labelled as a sample and asks for confirmation after payment.
5. The user replies yes. The app shows a ticket with the PNR, passenger, flight, route, date, total travel time and fare. The city and date the model read from the user's text are visible in the replies from steps 1 to 2.

## 4. Out of scope for this release

- User accounts and login
- Real payments and payment providers
- Saved bookings, a database, or booking history
- Live airline data. Flights are generated sample data.
- Live airport or flight schedules. The model supplies only the city, country and airport code.
- Cancelling or changing a booking
- Sending tickets by email or SMS
- Checking passport numbers against real issuing rules
- Languages other than English
- Opening hours from public pages (see section 13)

## 5. Architecture and layout

- Backend: FastAPI, folder `backend/app/` (one module, `main.py`, for v1)
- Frontend: React + TypeScript + Vite, plain CSS, folder `frontend/`
- Storage: none on the server. The browser holds the conversation state and sends it with each request.
- The model sits behind `LLMClient` (protocol) with one implementation, `OpenRouterClient`, in `backend/app/main.py`.
- Retrieval: none in v1
- Persistence: none in v1, so no `Repository` is needed

## 6. Functional requirements

- **FR-1** The user can enter a name, a departure city and a destination city (any real city), and a travel date that is today or later. Each is tested by the flow tests.
- **FR-2** When a place is not recognised as a real city, the app asks the user for a real city and keeps the step. The departure and destination must differ.
- **FR-3** The app asks for a passport number only when the route is international, where international means the two cities are in different countries. A passport number must be one letter followed by seven digits. Other input is rejected and the app asks again.
- **FR-4** The app shows the matching flights for the trip type. Non-stop shows only flights with no stop. Connecting shows only flights with one stop. Each flight shows airline, departure time, total travel time, route and fare.
- **FR-5** The app repeats the city and date it resolved from the user's text, so the user can see the model's contribution and correct it.
- **FR-6** When the model is unavailable (missing key, network error or an error status), the app shows a message, keeps the user's current step and text, and lets the user send the same answer again.
- **FR-7** The app shows a sample QR code, labelled as sample, only after the user confirms the booking.
- **FR-8** The app issues a 6-character PNR only after the user confirms payment with yes. A declined payment issues no ticket.
- **FR-9** If the user says domestic but the route is international (or the reverse), the app says so and follows the route.
- **FR-10** The passport number is shown on the ticket only for international bookings.

## 7. API (if there is one)

- `GET /api/health` → `{status, model, llm_configured}`. Built.
- `POST /api/chat` → request `{state: object, message: string (max 500 characters)}`, response `{state, reply, flights?, qr?, ticket?}`. Built.
- Error envelope: `{"error": {"code", "message", "request_id"}}`. Built for VALIDATION_ERROR and INTERNAL_ERROR. A model failure (including a missing key and a 429 from OpenRouter) is returned as a normal chat reply with `model_error: true` (FR-6), so the browser keeps the user's text. RATE_LIMITED and LLM_NOT_CONFIGURED are not separate codes yet.
- Every response carries an `X-Request-ID` header, and the same ID is in each log line and error body.

## 8. Data and personal data

- Data stored: none on the server. The browser keeps the name, cities, date, passport number and selected flight for the current booking. Retention: none on the server; refreshing the page clears the browser state.
- Never logged: names, passport numbers, and free text from users. No logging exists yet, so this is a rule for any logging added.
- Only the city or date text the user types is sent to OpenRouter. The name and passport number are never sent to the model.
- Audit history: none. Roles: one (the user). Multi-tenancy: none.
- Login: none.

## 9. The model

- Provider: OpenRouter
- Model name: `openai/gpt-4o-mini` by default, from the `OPENROUTER_MODEL` setting
- System prompt: `backend/app/prompts/system.md`, loaded at startup. Task text for city and date is in `main.py`.
- Output: JSON `{"value": ...}`, validated in code. A place needs a city, a country and a 3-letter airport code. A date must parse as an ISO date. Anything else is treated as not understood.
- Task: one job only, resolve a city (to a city name, country and airport code) or a travel date from the user's text.
- Max tokens per call: 60 (`MAX_TOKENS` in `main.py`).
- Requests per session: at most one model call per user message. The name, passport, yes/no and flight steps make no model call. No session limit exists yet.
- Temperature: 0.

## 10. Quality gates and dependencies

pytest with the model mocked (flow tests use stub extractors, LLM client tests use a fake HTTP call); ruff check and ruff format check; `tsc` and `vite build` (in `npm run build`); oxlint; all run in CI (`.github/workflows/ci.yml`). Vitest: not used in v1.

Dependencies:
- Backend: fastapi, uvicorn[standard], httpx, python-dotenv, qrcode. Dev: pytest, ruff (added to check style in CI; see plan.md).
- Frontend: react, react-dom, vite, @vitejs/plugin-react, typescript, oxlint.

Anything added later is recorded in `specs/001-flight-booking/plan.md` with a reason.

## 11. Run modes

- Development: two terminals. In `backend/`, run `uv run uvicorn app.main:app --port 8010`. In `frontend/`, run `npm run dev`. Vite proxies `/api` to port 8010. Restart the backend after changing `.env`. `./run.sh` is not written yet.
- Demo machine: `docker compose up` is optional and not written yet.

## 12. Acceptance walkthrough

1. Open the app at the URL Vite prints (http://localhost:5173 by default; this project's dev server may use another port if 5173 is busy). You should see the welcome message asking for your full name.
2. Type `Asha Rao` and send. You should see: "Thanks, Asha Rao. Which city are you flying from?"
3. Type `Delhi`. You should see: "Got it, departing from Delhi. Which city are you flying to?"
4. Type `Mumbai`. You should see: "Flying from Delhi to Mumbai. What is your travel date?"
5. Type `15 Jan 2027`. You should see: "Travel date set to 2027-01-15. Are you looking for a domestic flight? (yes/no)"
6. Type `yes`. You should see: "Do you prefer a non-stop or a connecting flight, or either?"
7. Type `non-stop`. You should see a list of non-stop flights, each with airline, departure time, total travel time and fare.
8. Type `1`. You should see a booking summary ending with "Shall I confirm this booking? (yes/no)".
9. Type `yes`. You should see a sample QR code labelled "Sample QR for testing only".
10. Type `yes`. You should see "Payment received. Your flight is booked. PNR: " followed by 6 characters, and a ticket card with the booking details.

## 13. Later

- Check airport opening hours from public pages (stretch). No verified public source has been found yet.
- Cancel or change a booking
- Saved bookings with a database
- Email or SMS tickets
- Live airline data
- Real payments
- Airport and city data checked against a real source (today the model supplies the airport code)
- `docker compose` demo setup
- Passport checks against real issuing rules
- Languages other than English
