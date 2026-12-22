# Data model

No database. The conversation state is a JSON object the browser sends back each time.

## Conversation state (`state`)

| Field | Type | Notes |
|-------|------|-------|
| `step` | string | `name`, `source`, `destination`, `date`, `domestic`, `passport`, `trip_type`, `select_flight`, `confirm_booking`, `payment`, `done` |
| `name` | string | traveller's name |
| `source` | string | departure city, resolved by the model |
| `source_country` | string | country of the departure city |
| `source_code` | string | 3-letter airport code of the departure city |
| `destination` | string | arrival city |
| `destination_country` | string | country of the arrival city |
| `destination_code` | string | 3-letter airport code of the arrival city |
| `travel_date` | string | ISO date (YYYY-MM-DD) |
| `domestic` | boolean | true when the two countries are equal; decided in code |
| `passport` | string | one letter followed by seven digits; international only |
| `trip_type` | string | `nonstop`, `connecting` or `any` |
| `flights` | list | the flights shown for the trip type |
| `selected` | object | the flight the user chose |
| `pnr` | string | 6-character booking reference, set after payment is confirmed |

## Place lookup (model output, validated in code)

`{"city": str, "country": str, "code": "XXX"}`. Rejected if a field is missing or the code is not
three capital letters.

## Flight option (generated in code)

`airline`, `flight_number`, `source`, `destination`, `departure_time`, `stops`, `via` (a hub city
or null for non-stop), `travel_minutes`, `fare_inr`.

## Ticket (issued in code after payment)

`pnr`, `name`, `passport` (international only), `airline`, `flight_number`, `source`,
`destination`, `travel_date`, `departure_time`, `total_travel_time`, `stops`, `fare_inr`.
