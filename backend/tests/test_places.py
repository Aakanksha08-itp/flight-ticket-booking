from app.main import LLMError, extract_place, is_domestic, search_flights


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
