# Feature Specification: Skyline Booking Chatbot

**Feature Branch**: `001-flight-booking` (the repository has a `main` branch; this feature is in `specs/001-flight-booking/`)

**Created**: 2026-12-22

**Status**: Draft

**Input**: User description: "Skyline Booking helps a traveller who wants to try a sample flight booking do one booking from start to finish in chat. They type their name, cities, travel date and, for international trips, a passport number. The app uses an OpenRouter model to read the city and date text the user types, and they get a sample QR payment and a ticket with a 6-character PNR. It is done when a user reaches a ticket with a PNR in under three minutes, with no errors."

**Users**: A traveller who wants to see how a flight booking works. They know their cities and travel date. They do not know the booking steps, and they do not expect real payment.

## User Scenarios & Testing *(mandatory)*

### User Story 1 - Book a sample flight in one conversation (Priority: P1)

A traveller opens the chat, enters their details, picks a flight, pays with a sample QR code, and receives a ticket with a PNR.

**Why this priority**: This is the demo and the core value of the product. Without it there is nothing to ship.

**Independent Test**: Run the acceptance walkthrough in `prd.md` section 12 from start to finish, with the model replaced by a stand-in that accepts known city and date text.

**Acceptance Scenarios**:

1. **Given** a new conversation, **When** the user enters a name, a departure city, a destination city, a future travel date, answers "yes" to domestic, chooses non-stop, picks a flight and confirms it, **Then** the app shows a sample QR code labelled as sample.
2. **Given** the user has seen the sample QR code, **When** the user replies "yes" to confirm payment, **Then** the app shows a ticket with a 6-character PNR, passenger name, airline and flight number, route, date, departure time, total travel time and fare.
3. **Given** the route is international, **When** the user answers "no" to domestic, **Then** the app asks for a passport number before it shows any flights, and the ticket shows that passport number.
4. **Given** the user chooses connecting, **When** flights are listed, **Then** every listed flight has one stop and shows its total travel time.
5. **Given** the user typed a city or a date, **When** the app moves on, **Then** the reply repeats the city or date the app understood, so the user can see what was read.

---

### User Story 2 - Clear failure handling (Priority: P2)

When the assistant cannot read the user's text, the user is told what happened and keeps their place in the conversation. Their typed text is never lost.

**Why this priority**: The demo must still be usable when the model is unavailable, and users must not lose their answers.

**Independent Test**: Make the model stand-in fail in each way (not configured, error response, unreachable, rate limited) and check the reply and the conversation step.

**Acceptance Scenarios**:

1. **Given** the model key is not configured, **When** the user enters a city, **Then** the app shows a message that the assistant is not set up, keeps the current step, and lets the user send the same city again.
2. **Given** the model provider returns an error or cannot be reached, **When** the user enters a city or date, **Then** the app shows a message, keeps the current step and the user's text, and lets the user send the same answer again.
3. **Given** the model provider reports that the request was rate limited, **When** the user enters a city or date, **Then** the app shows a message that it is busy and asks the user to try again, keeping the current step and text.
4. **Given** a request is invalid (for example a message longer than 500 characters), **When** it reaches the chat endpoint, **Then** the app returns a VALIDATION_ERROR in the error envelope and the conversation is unchanged.

---

### User Story 3 - Everyday usability (Priority: P3)

A user can tell that the app is working and understands what to type next.

**Why this priority**: Improves the demo experience, but the flow works without it.

**Independent Test**: Load the page, send a message, and check the waiting indicator, the welcome text and the replies.

**Acceptance Scenarios**:

1. **Given** the user has sent a message, **When** the app is waiting for a reply, **Then** a "Checking..." indicator is shown and the send control is disabled.
2. **Given** a new visit, **When** the page loads, **Then** the welcome message asks for the user's full name.
3. **Given** a booking is complete, **When** the user looks at the input, **Then** the input is disabled and says that the booking is complete and the page must be refreshed to start again.
4. **Given** a user wants to start over, **When** they refresh the page, **Then** the conversation starts from the welcome message.

---

### User Story 4 - Operability (Priority: P4)

Someone running or checking the app can see whether it is healthy and can trace a failed request.

**Why this priority**: Needed to run the demo reliably and to keep CI green. Not visible to travellers.

**Independent Test**: Call the health endpoint, trigger an error, and check that the error carries a request ID. Push a change and check that CI runs the tests and the build.

**Acceptance Scenarios**:

1. **Given** the app is running, **When** a client calls the health endpoint, **Then** it receives `status`, `model` and `llm_configured`.
2. **Given** any error response from the chat endpoint, **When** the client reads it, **Then** the body follows the error envelope with `code`, `message` and `request_id`.
3. **Given** a change is pushed, **When** CI runs, **Then** backend tests and the frontend build must both pass before the change is accepted.

---

### Edge Cases

- What happens when the text is not a real city? The app asks for a real city and keeps the step (FR-2).
- What happens when the departure and destination are the same city? The app asks for a different destination (FR-2).
- What happens when the travel date is in the past? The app asks for a future date (FR-1).
- What happens when the passport number is not one letter followed by seven digits? The app rejects it and asks again (FR-3).
- What happens when the user says "domestic" for an international route, or the reverse? The app follows the route and says so (FR-9).
- What happens when the user declines payment? No ticket is issued and the app waits for payment confirmation (FR-8).
- What happens when the user types an empty message? The app asks for a reply and does not change the step.
- What happens when a user types a message longer than 500 characters? The request is rejected with VALIDATION_ERROR and the conversation is unchanged (User Story 2).

## Requirements *(mandatory)*

### Functional Requirements

Copied verbatim from `prd.md` section 6.

- **FR-1** The user can enter a name, a departure city and a destination city (any real city), and a travel date that is today or later. Each is tested by the flow tests.
- **FR-2** When a place is not recognised as a real city, the app asks the user for a real city and keeps the step. The departure and destination must differ.
- **FR-3** The app asks for a passport number only when the route is international. A passport number must be one letter followed by seven digits. Other input is rejected and the app asks again.
- **FR-4** The app shows the matching flights for the trip type. Non-stop shows only flights with no stop. Connecting shows only flights with one stop. Each flight shows airline, departure time, total travel time, route and fare.
- **FR-5** The app repeats the city and date it read from the user's text, so the user can see the model's contribution and correct it.
- **FR-6** When the model is unavailable (missing key, network error or an error status), the app shows a message, keeps the user's current step and text, and lets the user send the same answer again.
- **FR-7** The app shows a sample QR code, labelled as sample, only after the user confirms the booking.
- **FR-8** The app issues a 6-character PNR only after the user confirms payment with yes. A declined payment issues no ticket.
- **FR-9** If the user says domestic but the route is international (or the reverse), the app says so and follows the route.
- **FR-10** The passport number is shown on the ticket only for international bookings.

### Key Entities

- **Booking conversation**: The state of one booking in progress. Holds the user's name, cities, travel date, domestic answer, passport number (international only), trip type, the flights shown, the chosen flight and the PNR once issued. Kept by the browser, not on the server.
- **Flight option**: One flight shown to the user. Has an airline, flight number, route, departure time, number of stops (and the stop city if connecting), total travel time and fare.
- **Ticket**: The result of a confirmed booking. Has the PNR, passenger name, passport number (international only), flight details, travel date and fare.

### Test Traceability

Each FR maps to at least one automated test with the model mocked. "Covered" means a test exists today. "Planned" means the test must be written before the task is done.

| FR | Test(s) | Status |
|----|---------|--------|
| FR-1 | `test_past_travel_date_is_rejected`, `test_domestic_nonstop_booking_issues_ticket_without_passport`, `test_any_city_the_model_resolves_can_be_booked` | Covered |
| FR-2 | `test_unrecognised_place_asks_for_a_real_city_and_keeps_step`, `test_unknown_place_is_rejected_and_step_is_kept`, `test_destination_must_differ_from_source` | Covered |
| FR-3 | `test_international_route_requires_passport_before_flight_search`, `test_invalid_passport_is_rejected_and_step_is_kept` | Covered |
| FR-4 | `test_nonstop_lists_only_direct_flights`, `test_connecting_lists_only_one_stop_flights` | Covered |
| FR-5 | `test_reply_repeats_understood_city_and_date` | Covered |
| FR-6 | `test_model_failure_keeps_step_and_flags_model_error`, `test_missing_key_raises_before_any_network_call`, `test_rate_limit_status_gives_busy_message`, `test_unreachable_provider_raises_llm_error` | Covered (backend). Frontend text-keeping: planned (T14) |
| FR-7 | `test_qr_is_shown_only_after_booking_is_confirmed` | Covered |
| FR-8 | `test_declined_payment_does_not_issue_ticket`, `test_domestic_nonstop_booking_issues_ticket_without_passport` | Covered |
| FR-9 | `test_domestic_answer_on_international_route_follows_route` | Covered |
| FR-10 | `test_domestic_nonstop_booking_issues_ticket_without_passport`, `test_international_route_asks_for_passport_and_keeps_it_on_ticket` | Covered |
