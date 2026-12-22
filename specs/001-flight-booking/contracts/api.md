# API contract

Base URL: `/api`. Every response carries an `X-Request-ID` header.

## GET /api/health

Response 200:

```json
{"status": "ok", "model": "openai/gpt-4o-mini", "llm_configured": true}
```

`llm_configured` is true when `OPENROUTER_API_KEY` is set. The key itself is never returned.

## POST /api/chat

Request:

```json
{"state": {"step": "name"}, "message": "Asha Rao"}
```

`message` is at most 500 characters. `state` is the conversation state from the previous response
(or `{"step": "name"}` for a new conversation).

Response 200:

```json
{
  "state": {"step": "source", "name": "Asha Rao"},
  "reply": "Thanks, Asha Rao. Which city are you flying from?",
  "flights": null,
  "qr": null,
  "ticket": null,
  "model_error": false
}
```

- `flights`: present when the app lists flights (step `select_flight`).
- `qr`: a data URI, present after the booking is confirmed (step `payment`).
- `ticket`: present when the booking is complete (step `done`).
- `model_error`: true when the model failed, so the browser keeps the user's text.

## Error envelope

Any error returns:

```json
{"error": {"code": "VALIDATION_ERROR", "message": "The request is not valid.", "request_id": "abc123"}}
```

Codes: `VALIDATION_ERROR` (422), `RATE_LIMITED` (429), `LLM_NOT_CONFIGURED` (503),
`INTERNAL_ERROR` (500).
