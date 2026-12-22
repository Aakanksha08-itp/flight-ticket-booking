# Data model

No database. The conversation state is a JSON object the browser sends back each time.

## Conversation state
- `step`: where the conversation is (`name`, `source`, `destination`, `date`, `domestic`, `passport`, `trip_type`, `select_flight`, `confirm_booking`, `payment`, `done`).
- `name`: the traveller's name.
- `source`, `source_country`, `source_code`: the departure city, its country and 3-letter airport code, resolved by the model and checked in code.
- `destination`, `destination_country`, `destination_code`: the same for the arrival city.
- `travel_date`: ISO date (YYYY-MM-DD), resolved by the model and checked in code.
- `domestic`: true when the two countries are the same. Decided in code.
- `passport`: one letter followed by seven digits. Present only for international routes.
- `trip_type`: `nonstop`, `connecting` or `any`.
- `flights`: the flights shown for the trip type.
- `selected`: the flight the user chose.
- `pnr`: the 6-character booking reference, set after payment is confirmed.

## Place lookup (model output)
- `{"city": str, "country": str, "code": "XXX"}`. Rejected in code if a field is missing or the code is not three capital letters.

## Flight option (generated in code)
- `airline`, `flight_number`, `source`, `destination`, `departure_time`, `stops`, `via` (a hub city, or null for non-stop), `travel_minutes`, `fare_inr`.
