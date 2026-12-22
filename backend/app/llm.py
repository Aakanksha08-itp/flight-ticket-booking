"""The model layer: one protocol, one implementation, and the prompt file.

The app talks to a model only through LLMClient. Tests replace it with a fake.
"""

import json
import logging
import re
from datetime import date
from pathlib import Path
from typing import Any, Protocol

import httpx

from app.config import get_settings

logger = logging.getLogger("skyline")

SYSTEM_PROMPT = (Path(__file__).resolve().parent / "prompts" / "system.md").read_text(
    encoding="utf-8"
)

OPENROUTER_URL = "https://openrouter.ai/api/v1/chat/completions"
MAX_TOKENS = 60  # the model only returns a short JSON value


class LLMError(Exception):
    """Raised when the model cannot give a usable answer."""


class LLMClient(Protocol):
    """The only way the app talks to a model. Tests replace it with a fake."""

    def complete_json(self, system_prompt: str, user_text: str) -> Any: ...


class OpenRouterClient:
    """The one LLMClient implementation: calls OpenRouter and returns the JSON "value"."""

    def __init__(self, api_key: str, model: str) -> None:
        self.api_key = api_key
        self.model = model

    def complete_json(self, system_prompt: str, user_text: str) -> Any:
        # One retry if the reply cannot be read. Missing keys and provider errors are not retried.
        try:
            return self._complete_once(system_prompt, user_text)
        except LLMError as error:
            if "could not read" not in str(error):
                raise
            return self._complete_once(system_prompt, user_text)

    def _complete_once(self, system_prompt: str, user_text: str) -> Any:
        if not self.api_key:
            raise LLMError(
                "OPENROUTER_API_KEY is missing. Add it to the .env file at the project root and restart the server."
            )
        payload = {
            "model": self.model,
            "temperature": 0,
            "max_tokens": MAX_TOKENS,
            "messages": [
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_text},
            ],
        }
        try:
            response = httpx.post(
                OPENROUTER_URL,
                headers={"Authorization": f"Bearer {self.api_key}"},
                json=payload,
                timeout=30.0,
            )
        except httpx.HTTPError as error:
            raise LLMError("Could not reach OpenRouter.") from error

        if response.status_code == 429:
            raise LLMError(
                "The assistant is busy right now. Please try again in a moment."
            )
        if response.status_code != 200:
            raise LLMError(f"OpenRouter returned status {response.status_code}.")

        try:
            body = response.json()
            usage = body.get("usage") or {}
            logger.info(
                "model_call model=%s total_tokens=%s",
                self.model,
                usage.get("total_tokens"),
            )
            content = body["choices"][0]["message"]["content"]
            # Pull out the JSON object even if the model adds text or code fences.
            match = re.search(r"\{.*\}", content, re.DOTALL)
            return json.loads(match.group(0)).get("value")
        except (KeyError, IndexError, TypeError, ValueError, AttributeError) as error:
            raise LLMError("OpenRouter gave an answer I could not read.") from error


def default_client() -> LLMClient:
    # Reads the settings on each call so a changed .env is picked up after a restart.
    settings = get_settings()
    return OpenRouterClient(
        api_key=(settings.openrouter_api_key or "").strip(),
        model=settings.model,
    )


def extract_place(text: str, client: LLMClient | None = None) -> dict[str, str] | None:
    """Ask the model for the city, country and main airport code of a place the user named.

    Returns {"city", "country", "code"} or None. Every field is checked in code before use.
    """
    prompt = (
        "Task: identify the city the user named. Reply with a JSON object of the form "
        '{"value": {"city": "...", "country": "...", "code": "XXX"}}. '
        "Use the English city name, the English country name, and the 3-letter IATA code of its main airport. "
        'If the text does not name a real city, use {"value": null}.'
    )
    value = (client or default_client()).complete_json(
        f"{SYSTEM_PROMPT}\n\n{prompt}", text
    )
    if not isinstance(value, dict):
        return None
    city = str(value.get("city") or "").strip()
    country = str(value.get("country") or "").strip()
    code = str(value.get("code") or "").strip().upper()
    if not city or not country or not re.fullmatch(r"[A-Z]{3}", code):
        return None
    return {"city": city, "country": country, "code": code}


def extract_date(text: str, today: date, client: LLMClient | None = None) -> str | None:
    prompt = (
        f"Task: today is {today.isoformat()}. Convert the user's travel date to YYYY-MM-DD. "
        "If the year is missing, use the next occurrence on or after today. "
        "If the text is not a date, use null. "
        'Reply only with JSON such as {"value": "2027-01-15"} or {"value": null}.'
    )
    value = (client or default_client()).complete_json(
        f"{SYSTEM_PROMPT}\n\n{prompt}", text
    )
    if not isinstance(value, str):
        return None
    try:
        return date.fromisoformat(value).isoformat()
    except ValueError:
        return None
