"""Shared test fixtures. The model is always faked here; no test makes a network call."""

from typing import Any


class FakeLLMClient:
    """A stand-in for LLMClient that returns fixed values from a table."""

    def __init__(
        self, places: dict[str, Any] | None = None, dates: dict[str, str] | None = None
    ):
        self.places = places or {}
        self.dates = dates or {}

    def complete_json(self, system_prompt: str, user_text: str) -> Any:
        # The task text tells us whether this is a place or a date lookup.
        if "identify the city" in system_prompt:
            return self.places.get(user_text.strip().casefold())
        if "travel date" in system_prompt:
            return self.dates.get(user_text.strip())
        return None
