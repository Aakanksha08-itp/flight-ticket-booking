"""Flight ticket booking chatbot API.

One endpoint: POST /api/chat. The browser keeps the conversation state and
sends it back with every message, so this server stores nothing.
"""

import base64
import hashlib
import io
import json
import logging
import os
import re
import secrets
import time
import uuid
from collections.abc import Callable
from datetime import date
from pathlib import Path
from typing import Any, Protocol

import httpx
import qrcode
import qrcode.image.svg
from dotenv import load_dotenv
from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from pydantic import BaseModel, Field

# Load the project-root .env (backend/app/main.py -> parents[2]) so OPENROUTER_API_KEY is set.
load_dotenv(Path(__file__).resolve().parents[2] / ".env")

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
logger = logging.getLogger("skyline")

SYSTEM_PROMPT = (Path(__file__).resolve().parent / "prompts" / "system.md").read_text(
    encoding="utf-8"
)

OPENROUTER_URL = "https://openrouter.ai/api/v1/chat/completions"
DEFAULT_MODEL = "openai/gpt-4o-mini"
MAX_TOKENS = 60  # the model only returns a short JSON value

# ---------------------------------------------------------------- sample data

# Major hubs used as the stop city on connecting flights. Not the user's cities.
# City names, airport codes and countries come from the model (see extract_place).
HUB_CITIES = [
    ("Dubai", "DXB", "United Arab Emirates"),
    ("Singapore", "SIN", "Singapore"),
    ("London", "LHR", "United Kingdom"),
    ("Mumbai", "BOM", "India"),
    ("Delhi", "DEL", "India"),
    ("Bengaluru", "BLR", "India"),
]

DOMESTIC_AIRLINES = [
    ("IndiGo", "6E"),
    ("Air India", "AI"),
    ("Akasa Air", "QP"),
    ("SpiceJet", "SG"),
]
INTERNATIONAL_AIRLINES = [
    ("Air India", "AI"),
    ("Emirates", "EK"),
    ("Singapore Airlines", "SQ"),
    ("British Airways", "BA"),
    ("Qatar Airways", "QR"),
]

DEPARTURE_TIMES = ["06:15", "11:40", "18:25", "21:05"]
# Two non-stop and two connecting options per search.
STOPS = [0, 0, 1, 1]
LAYOVER_MINUTES = 75
DOMESTIC_FARE_INR = 4000
INTERNATIONAL_FARE_INR = 28000

PNR_ALPHABET = "ABCDEFGHJKLMNPQRSTUVWXYZ23456789"  # no 0, O, 1 or I
PASSPORT_PATTERN = re.compile(r"^[A-Z][0-9]{7}$")  # one letter followed by seven digits
YES_WORDS = {
    "yes",
    "y",
    "yeah",
    "yep",
    "sure",
    "confirm",
    "ok",
    "okay",
    "correct",
    "done",
    "paid",
}
NO_WORDS = {"no", "n", "nope"}


def format_duration(minutes: int) -> str:
    hours, remainder = divmod(minutes, 60)
    return f"{hours}h {remainder:02d}m"


def is_domestic(source_country: str, destination_country: str) -> bool:
    # Domestic means both places are in the same country. Comparison is case-insensitive.
    return source_country.strip().casefold() == destination_country.strip().casefold()


def search_flights(
    source: str, destination: str, travel_date: str, domestic: bool
) -> list[dict]:
    # Hash the search inputs so the same search always returns the same flights.
    seed = int(
        hashlib.sha256(f"{source}|{destination}|{travel_date}".encode()).hexdigest(), 16
    )
    if domestic:
        airlines = DOMESTIC_AIRLINES
        base_minutes, base_fare = 90 + (seed % 8) * 20, DOMESTIC_FARE_INR
    else:
        airlines = INTERNATIONAL_AIRLINES
        base_minutes, base_fare = 240 + (seed % 8) * 30, INTERNATIONAL_FARE_INR

    hub_names = [
        name
        for name, _code, _country in HUB_CITIES
        if name not in (source, destination)
    ]
    results = []
    for index, stops in enumerate(STOPS):
        airline, code = airlines[(seed + index) % len(airlines)]
        results.append(
            {
                "airline": airline,
                "flight_number": f"{code}{100 + (seed >> (index * 4)) % 900}",
                "source": source,
                "destination": destination,
                "departure_time": DEPARTURE_TIMES[index],
                "stops": stops,
                "via": hub_names[seed % len(hub_names)] if stops else None,
                # Connecting flights add the layover to the total travel time.
                "travel_minutes": base_minutes + (LAYOVER_MINUTES if stops else 0),
                # Connecting flights are slightly cheaper.
                "fare_inr": base_fare
                + ((seed >> index) % 5) * 250
                - (1000 if stops else 0),
            }
        )
    return results


def make_pnr() -> str:
    return "".join(secrets.choice(PNR_ALPHABET) for _ in range(6))


def make_qr_data_uri(payload: str) -> str:
    image = qrcode.make(payload, image_factory=qrcode.image.svg.SvgPathImage)
    buffer = io.BytesIO()
    image.save(buffer)
    return "data:image/svg+xml;base64," + base64.b64encode(buffer.getvalue()).decode(
        "ascii"
    )


# ------------------------------------------------------------------- OpenRouter


class LLMError(Exception):
    """Raised when OpenRouter cannot give a usable answer."""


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
    return OpenRouterClient(
        api_key=os.getenv("OPENROUTER_API_KEY", "").strip(),
        model=os.getenv("OPENROUTER_MODEL", DEFAULT_MODEL),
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


# ------------------------------------------------------------- conversation flow

PlaceExtractor = Callable[[str], "dict[str, str] | None"]
DateExtractor = Callable[[str, date], "str | None"]


def initial_state() -> dict[str, Any]:
    return {"step": "name"}


def _reply(state: dict, text: str, **extra: Any) -> dict[str, Any]:
    return {"state": state, "reply": text, **extra}


def _parse_yes_no(text: str) -> bool | None:
    word = text.strip().lower().rstrip(".!?")
    if word in YES_WORDS:
        return True
    if word in NO_WORDS:
        return False
    return None


def _parse_trip_type(text: str) -> str | None:
    # Treat "non-stop", "non stop" and "nonstop" the same.
    word = re.sub(r"[\s-]+", "", text.strip().lower())
    if word in {"nonstop", "direct"}:
        return "nonstop"
    if word in {"connecting", "connection", "onestop", "1stop"}:
        return "connecting"
    if word in {"either", "any", "both", "anything"}:
        return "any"
    return None


def _stop_label(flight: dict) -> str:
    return "Non-stop" if flight["stops"] == 0 else f"1 stop via {flight['via']}"


def _show_flights(state: dict) -> dict:
    all_flights = search_flights(
        state["source"], state["destination"], state["travel_date"], state["domestic"]
    )
    trip_type = state["trip_type"]
    matching = [
        flight
        for flight in all_flights
        if trip_type == "any" or (trip_type == "nonstop") == (flight["stops"] == 0)
    ]
    state["flights"] = matching
    state["step"] = "select_flight"
    lines = [
        f"{index}. {f['airline']} {f['flight_number']} | {f['source']} -> {f['destination']} | "
        f"Departs {f['departure_time']} | Total travel time {format_duration(f['travel_minutes'])} | "
        f"{_stop_label(f)} | INR {f['fare_inr']:,}"
        for index, f in enumerate(matching, 1)
    ]
    kind = "domestic" if state["domestic"] else "international"
    text = (
        f"Here are the available {kind} flights from {state['source']} to {state['destination']} "
        f"on {state['travel_date']}:\n"
        + "\n".join(lines)
        + "\n\nReply with the flight number (for example 1) to choose a flight."
    )
    return _reply(state, text, flights=matching)


def handle_message(
    state: dict | None,
    message: str,
    extract_place: PlaceExtractor = extract_place,
    extract_date: DateExtractor = extract_date,
    today: date | None = None,
) -> dict[str, Any]:
    """Process one user message and return the next state plus the bot reply."""
    state = dict(state or initial_state())
    text = (message or "").strip()
    today = today or date.today()
    step = state.get("step", "name")
    if not text:
        return _reply(state, "Please type a reply so I can continue.")

    try:
        if step == "name":
            if not re.search(r"[A-Za-z]", text) or not 2 <= len(text) <= 80:
                return _reply(state, "Please enter your full name (2 to 80 letters).")
            state["name"] = text
            state["step"] = "source"
            return _reply(state, f"Thanks, {text}. Which city are you flying from?")

        if step == "source":
            place = extract_place(text)
            if place is None:
                return _reply(
                    state,
                    "I could not find that city. Please name a real city, for example Delhi or London.",
                )
            state["source"] = place["city"]
            state["source_country"] = place["country"]
            state["source_code"] = place["code"]
            state["step"] = "destination"
            return _reply(
                state,
                f"Got it, departing from {place['city']}. Which city are you flying to?",
            )

        if step == "destination":
            place = extract_place(text)
            if place is None:
                return _reply(
                    state,
                    "I could not find that city. Please name a real city, for example Delhi or London.",
                )
            if place["city"].casefold() == state["source"].casefold():
                return _reply(
                    state,
                    "The destination must be different from the departure city. Where would you like to fly to?",
                )
            state["destination"] = place["city"]
            state["destination_country"] = place["country"]
            state["destination_code"] = place["code"]
            state["step"] = "date"
            return _reply(
                state,
                f"Flying from {state['source']} to {state['destination']}. What is your travel date? (for example 15 Jan 2027)",
            )

        if step == "date":
            travel_date = extract_date(text, today)
            if travel_date is None:
                return _reply(
                    state,
                    "I could not read that date. Please enter a date such as 15 Jan 2027.",
                )
            if date.fromisoformat(travel_date) < today:
                return _reply(
                    state,
                    "The travel date cannot be in the past. Please enter a future date.",
                )
            state["travel_date"] = travel_date
            state["step"] = "domestic"
            return _reply(
                state,
                f"Travel date set to {travel_date}. Are you looking for a domestic flight? (yes/no)",
            )

        if step == "domestic":
            answer = _parse_yes_no(text)
            if answer is None:
                return _reply(
                    state,
                    "Please answer yes or no: are you looking for a domestic flight?",
                )
            # The route decides the answer, so the cities win over what the user said.
            route_is_domestic = is_domestic(
                state["source_country"], state["destination_country"]
            )
            note = ""
            if answer != route_is_domestic:
                kind = "a domestic" if route_is_domestic else "an international"
                note = f"\nNote: {state['source']} to {state['destination']} is {kind} route, so I will show those flights."
            state["domestic"] = route_is_domestic
            if route_is_domestic:
                state["step"] = "trip_type"
                return _reply(
                    state,
                    "Do you prefer a non-stop or a connecting flight, or either? (non-stop/connecting/either)"
                    + note,
                )
            state["step"] = "passport"
            return _reply(
                state,
                "This is an international flight, so I need your passport number."
                + note,
            )

        if step == "passport":
            passport = re.sub(r"\s+", "", text).upper()
            if not PASSPORT_PATTERN.match(passport):
                return _reply(
                    state,
                    "Please enter a valid passport number (one letter followed by seven digits).",
                )
            state["passport"] = passport
            state["step"] = "trip_type"
            return _reply(
                state,
                "Thanks. Do you prefer a non-stop or a connecting flight, or either? (non-stop/connecting/either)",
            )

        if step == "trip_type":
            trip_type = _parse_trip_type(text)
            if trip_type is None:
                return _reply(
                    state, "Please reply with non-stop, connecting or either."
                )
            state["trip_type"] = trip_type
            return _show_flights(state)

        if step == "select_flight":
            options = state.get("flights", [])
            if not text.isdigit() or not 1 <= int(text) <= len(options):
                return _reply(
                    state,
                    f"Please reply with a flight number between 1 and {len(options)}.",
                )
            flight = options[int(text) - 1]
            state["selected"] = flight
            state["step"] = "confirm_booking"
            lines = [
                "Booking summary:",
                f"Passenger: {state['name']}",
            ]
            if state.get("passport"):
                lines.append(f"Passport: {state['passport']}")
            lines += [
                f"Flight: {flight['airline']} {flight['flight_number']}",
                f"Route: {flight['source']} -> {flight['destination']} on {state['travel_date']}",
                f"Departs: {flight['departure_time']}",
                f"Total travel time: {format_duration(flight['travel_minutes'])} ({_stop_label(flight)})",
                f"Fare: INR {flight['fare_inr']:,}",
                "",
                "Shall I confirm this booking? (yes/no)",
            ]
            return _reply(state, "\n".join(lines))

        if step == "confirm_booking":
            answer = _parse_yes_no(text)
            if answer is None:
                return _reply(
                    state,
                    "Please reply yes to confirm the booking or no to pick another flight.",
                )
            if not answer:
                state["step"] = "select_flight"
                return _reply(
                    state,
                    "No problem. Reply with another flight number to choose a different flight.",
                    flights=state.get("flights", []),
                )
            flight = state["selected"]
            state["step"] = "payment"
            payload = f"SAMPLE-PAYMENT|FLIGHT={flight['flight_number']}|AMOUNT=INR {flight['fare_inr']}"
            return _reply(
                state,
                f"Please scan this sample QR code to pay INR {flight['fare_inr']:,}. Reply yes once the payment is done.",
                qr=make_qr_data_uri(payload),
            )

        if step == "payment":
            answer = _parse_yes_no(text)
            if answer is None:
                return _reply(
                    state, "Have you completed the payment? Please reply yes or no."
                )
            if not answer:
                return _reply(
                    state, "No problem. Reply yes once the payment is complete."
                )
            flight = state["selected"]
            pnr = make_pnr()
            state["pnr"] = pnr
            state["step"] = "done"
            ticket = {
                "pnr": pnr,
                "name": state["name"],
                "passport": state.get("passport"),
                "airline": flight["airline"],
                "flight_number": flight["flight_number"],
                "source": flight["source"],
                "destination": flight["destination"],
                "travel_date": state["travel_date"],
                "departure_time": flight["departure_time"],
                "total_travel_time": format_duration(flight["travel_minutes"]),
                "stops": _stop_label(flight),
                "fare_inr": flight["fare_inr"],
            }
            return _reply(
                state,
                f"Payment received. Your flight is booked. PNR: {pnr}. Your ticket details are below.",
                ticket=ticket,
            )

        if step == "done":
            return _reply(
                state,
                "Your booking is complete. Refresh the page to make a new booking.",
            )

    except LLMError as error:
        # Keep the same step so the user can send the same answer again.
        return _reply(
            state, f"Sorry, I could not process that. {error}", model_error=True
        )

    return _reply(
        state, "Something went wrong with the conversation. Please refresh the page."
    )


# ---------------------------------------------------------------------- API

app = FastAPI(title="Flight Ticket Booking Chatbot")

# The React dev server runs on port 5173.
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://127.0.0.1:5173"],
    allow_methods=["POST"],
    allow_headers=["Content-Type"],
)


class ChatRequest(BaseModel):
    state: dict[str, Any] = Field(default_factory=initial_state)
    message: str = Field(default="", max_length=500)


class ChatResponse(BaseModel):
    state: dict[str, Any]
    reply: str
    flights: list[dict[str, Any]] | None = None
    qr: str | None = None
    ticket: dict[str, Any] | None = None
    # True when the model failed, so the browser can put the user's text back in the box.
    model_error: bool = False


def error_envelope(
    status: int, code: str, message: str, request_id: str
) -> JSONResponse:
    # Every error uses the same shape: {"error": {"code", "message", "request_id"}}.
    body = {"error": {"code": code, "message": message, "request_id": request_id}}
    return JSONResponse(status_code=status, content=body)


@app.middleware("http")
async def request_id_and_timing(request: Request, call_next):
    # One ID per request, returned in a header and logged. The user's text is never logged.
    request_id = uuid.uuid4().hex[:12]
    request.state.request_id = request_id
    started = time.perf_counter()
    response = await call_next(request)
    elapsed_ms = round((time.perf_counter() - started) * 1000)
    response.headers["X-Request-ID"] = request_id
    logger.info(
        "request_id=%s method=%s path=%s status=%s ms=%s",
        request_id,
        request.method,
        request.url.path,
        response.status_code,
        elapsed_ms,
    )
    return response


@app.exception_handler(RequestValidationError)
async def validation_error_handler(request: Request, exc: RequestValidationError):
    request_id = getattr(request.state, "request_id", "unknown")
    return error_envelope(
        422, "VALIDATION_ERROR", "The request is not valid.", request_id
    )


@app.exception_handler(Exception)
async def unexpected_error_handler(request: Request, exc: Exception):
    request_id = getattr(request.state, "request_id", "unknown")
    logger.error(
        "request_id=%s unhandled error type=%s", request_id, type(exc).__name__
    )
    return error_envelope(
        500, "INTERNAL_ERROR", "Something went wrong on the server.", request_id
    )


@app.get("/api/health")
def health() -> dict[str, Any]:
    # Reports whether a key is set, never the key itself.
    configured = bool(os.getenv("OPENROUTER_API_KEY", "").strip())
    return {
        "status": "ok",
        "model": os.getenv("OPENROUTER_MODEL", DEFAULT_MODEL),
        "llm_configured": configured,
    }


@app.post("/api/chat", response_model=ChatResponse)
def chat(request: ChatRequest) -> dict[str, Any]:
    return handle_message(request.state, request.message)
