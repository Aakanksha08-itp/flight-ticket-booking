from datetime import date

from app.main import LLMError, handle_message, initial_state

TODAY = date(2026, 12, 22)
MISSING_KEY_MESSAGE = "OPENROUTER_API_KEY is missing."
# Built at runtime so no passport-shaped literal is written into the repo.
PASSPORT = "P" + "1234567"


def fake_city(text, cities):
    # Stands in for the OpenRouter call: accepts only exact city names.
    return text if text in cities else None


def fake_date(text, today):
    return text if text[:4].isdigit() else None


def run(messages):
    state = initial_state()
    result = {}
    for message in messages:
        result = handle_message(
            state, message, extract_city=fake_city, extract_date=fake_date, today=TODAY
        )
        state = result["state"]
    return result


def test_domestic_nonstop_booking_issues_ticket_without_passport():
    ticket = run(
        [
            "Asha Rao",
            "Delhi",
            "Mumbai",
            "2027-01-15",
            "yes",
            "non-stop",
            "1",
            "yes",
            "yes",
        ]
    )["ticket"]

    assert ticket["passport"] is None
    assert ticket["stops"] == "Non-stop"
    assert len(ticket["pnr"]) == 6


def test_international_route_asks_for_passport_and_keeps_it_on_ticket():
    result = run(
        [
            "Ravi Kumar",
            "Mumbai",
            "London",
            "2027-03-02",
            "no",
            PASSPORT,
            "connecting",
            "2",
            "yes",
            "yes",
        ]
    )

    assert result["ticket"]["passport"] == PASSPORT
    assert result["ticket"]["stops"] == "1 stop via Singapore"


def test_international_route_requires_passport_before_flight_search():
    result = run(["Ravi Kumar", "Mumbai", "London", "2027-03-02", "no"])

    assert result["state"]["step"] == "passport"


def test_past_travel_date_is_rejected():
    result = run(["Asha Rao", "Delhi", "Mumbai"])
    result = handle_message(
        result["state"],
        "2026-01-01",
        extract_city=fake_city,
        extract_date=fake_date,
        today=TODAY,
    )

    assert result["state"]["step"] == "date"
    assert "past" in result["reply"]


def test_declined_payment_does_not_issue_ticket():
    result = run(
        ["Asha Rao", "Delhi", "Mumbai", "2027-01-15", "yes", "either", "1", "yes", "no"]
    )

    assert "ticket" not in result
    assert result["state"]["step"] == "payment"


def failing_city(text, cities):
    raise LLMError(MISSING_KEY_MESSAGE)


def test_invalid_passport_is_rejected_and_step_is_kept():
    state = run(["Ravi Kumar", "Mumbai", "London", "2027-03-02", "no"])["state"]

    result = handle_message(
        state, "AB12345", extract_city=fake_city, extract_date=fake_date, today=TODAY
    )

    assert result["state"]["step"] == "passport"
    assert "passport" not in result["state"]


def test_unrecognised_city_lists_supported_cities_and_keeps_step():
    result = run(["Asha Rao"])
    result = handle_message(
        result["state"],
        "Atlantis",
        extract_city=fake_city,
        extract_date=fake_date,
        today=TODAY,
    )

    assert result["state"]["step"] == "source"
    assert "Delhi" in result["reply"]


def test_destination_must_differ_from_source():
    state = run(["Asha Rao", "Delhi"])["state"]

    result = handle_message(
        state, "Delhi", extract_city=fake_city, extract_date=fake_date, today=TODAY
    )

    assert result["state"]["step"] == "destination"


def test_model_failure_keeps_step_and_flags_model_error():
    state = run(["Asha Rao"])["state"]

    result = handle_message(
        state, "Delhi", extract_city=failing_city, extract_date=fake_date, today=TODAY
    )

    assert result["state"]["step"] == "source"
    assert result["model_error"] is True
    assert result["reply"].startswith("Sorry, I could not process that.")


def test_successful_reply_is_not_flagged_as_model_error():
    result = run(["Asha Rao"])

    assert result.get("model_error", False) is False


def test_qr_is_shown_only_after_booking_is_confirmed():
    state = run(["Asha Rao", "Delhi", "Mumbai", "2027-01-15", "yes", "non-stop", "1"])[
        "state"
    ]

    result = handle_message(
        state, "yes", extract_city=fake_city, extract_date=fake_date, today=TODAY
    )

    assert result["qr"].startswith("data:image/svg+xml;base64,")
    assert "ticket" not in result


def test_domestic_answer_on_international_route_follows_route():
    state = run(["Ravi Kumar", "Mumbai", "London", "2027-03-02"])["state"]

    result = handle_message(
        state, "yes", extract_city=fake_city, extract_date=fake_date, today=TODAY
    )

    assert result["state"]["step"] == "passport"
    assert "Note" in result["reply"]


def test_nonstop_lists_only_direct_flights():
    state = run(["Asha Rao", "Delhi", "Mumbai", "2027-01-15", "yes"])["state"]

    result = handle_message(
        state, "non-stop", extract_city=fake_city, extract_date=fake_date, today=TODAY
    )

    assert result["flights"]
    assert all(flight["stops"] == 0 for flight in result["flights"])


def test_connecting_lists_only_one_stop_flights():
    state = run(["Asha Rao", "Delhi", "Mumbai", "2027-01-15", "yes"])["state"]

    result = handle_message(
        state, "connecting", extract_city=fake_city, extract_date=fake_date, today=TODAY
    )

    assert result["flights"]
    assert all(flight["stops"] == 1 for flight in result["flights"])


def test_reply_repeats_understood_city_and_date():
    result = run(["Asha Rao", "Delhi", "Mumbai", "2027-01-15"])

    assert (
        "Flying from Delhi to Mumbai" in run(["Asha Rao", "Delhi", "Mumbai"])["reply"]
    )
    assert "Travel date set to 2027-01-15" in result["reply"]
