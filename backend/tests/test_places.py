from app.llm import LLMError, extract_date, extract_place
from app.main import is_domestic, search_flights


class FakeClient:
    def __init__(self, value=None, error=None):
        self.value = value
        self.error = error

    def complete_json(self, system_prompt, user_text):
        if self.error:
            raise self.error
        return self.value


def test_valid_place_reply_is_returned_with_country_and_code():
    place = {"city": "Paris", "country": "France", "code": "cdg"}

    assert extract_place("Paris", FakeClient(place)) == {
        "city": "Paris",
        "country": "France",
        "code": "CDG",
    }


def test_reply_without_three_letter_code_is_rejected():
    place = {"city": "Paris", "country": "France", "code": "PARIS"}

    assert extract_place("Paris", FakeClient(place)) is None


def test_reply_missing_country_is_rejected():
    assert extract_place("Paris", FakeClient({"city": "Paris", "code": "CDG"})) is None


def test_null_reply_means_not_a_city():
    assert extract_place("asdf", FakeClient(None)) is None


def test_model_error_is_raised_to_the_flow():
    try:
        extract_place("Paris", FakeClient(error=LLMError("busy")))
    except LLMError as error:
        assert "busy" in str(error)
    else:
        raise AssertionError("expected LLMError")


def test_domestic_compares_countries_case_insensitively():
    assert is_domestic("India", "india") is True
    assert is_domestic("India", "United Kingdom") is False


def test_connecting_stop_is_never_the_route_city():
    for flight in search_flights("Dubai", "Singapore", "2027-05-05", domestic=False):
        if flight["stops"]:
            assert flight["via"] not in ("Dubai", "Singapore")


def test_fake_llm_client_from_conftest_drives_extract_place():
    # Uses the shared FakeLLMClient so the conftest fake is exercised end to end.
    from tests.conftest import FakeLLMClient

    client = FakeLLMClient(
        places={"tokyo": {"city": "Tokyo", "country": "Japan", "code": "HND"}}
    )

    assert extract_place("Tokyo", client) == {
        "city": "Tokyo",
        "country": "Japan",
        "code": "HND",
    }
    assert extract_place("Nowhere", client) is None


def test_fake_llm_client_from_conftest_drives_extract_date():
    from datetime import date

    from tests.conftest import FakeLLMClient

    client = FakeLLMClient(dates={"2027-01-15": "2027-01-15"})

    assert extract_date("2027-01-15", date(2026, 12, 22), client) == "2027-01-15"
    assert extract_date("not a date", date(2026, 12, 22), client) is None
