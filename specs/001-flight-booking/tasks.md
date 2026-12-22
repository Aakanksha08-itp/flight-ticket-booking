# Tasks

Each task names the test that proves it. Tests mock the model.

- [x] T1 Flight search and domestic/international split by country. Tests: `test_domestic_nonstop_booking_issues_ticket_without_passport`, `test_domestic_is_decided_by_country_not_by_user_answer`, `test_domestic_compares_countries_case_insensitively`.
- [x] T2 Passport step for international routes, one letter and seven digits. Tests: `test_international_route_requires_passport_before_flight_search`, `test_invalid_passport_is_rejected_and_step_is_kept`.
- [x] T3 Non-stop and connecting filters. Tests: `test_nonstop_lists_only_direct_flights`, `test_connecting_lists_only_one_stop_flights`.
- [x] T4 Sample QR only after booking confirmation. Test: `test_qr_is_shown_only_after_booking_is_confirmed`.
- [x] T5 PNR only after payment yes. Tests: `test_declined_payment_does_not_issue_ticket`, `test_domestic_nonstop_booking_issues_ticket_without_passport`.
- [x] T6 Unrecognised place and same-city destination. Tests: `test_unrecognised_place_asks_for_a_real_city_and_keeps_step`, `test_destination_must_differ_from_source`.
- [x] T7 Model failure keeps step and text. Tests: `test_model_failure_keeps_step_and_flags_model_error`, `test_missing_key_raises_before_any_network_call`, `test_rate_limit_status_gives_busy_message`, `test_unreachable_provider_raises_llm_error`.
- [x] T8 Reply repeats the resolved city and date. Test: `test_reply_repeats_understood_city_and_date`.
- [x] T8b Model resolves any real city with its country and airport code. Tests: `test_any_city_the_model_resolves_can_be_booked`, `test_valid_place_reply_is_returned_with_country_and_code`, `test_reply_without_three_letter_code_is_rejected`, `test_reply_missing_country_is_rejected`, `test_null_reply_means_not_a_city`, `test_unknown_place_is_rejected_and_step_is_kept`.
- [x] T8c Connecting stop is never the route's own city. Test: `test_connecting_stop_is_never_the_route_city`.
- [x] T9 Health endpoint and error envelope with request ID. Tests: `test_health_reports_status_model_and_whether_key_is_set`, `test_validation_error_uses_error_envelope_with_request_id`.
- [x] T10 Unreadable model reply retried once. Test: `test_unreadable_reply_is_retried_once`.
- [x] T11 Passport write guard. Tests: `test_passport_guard_denies_a_write_with_passport_pattern`, `test_passport_guard_ignores_read_tools`.
- [x] T12 Secret guard and bouncer. Tests: `test_secret_guard_denies_a_write_with_key_shaped_text`, `test_bouncer_denies_recursive_delete`, `test_bouncer_denies_force_push_but_allows_force_with_lease`.
- [x] T13 Tests on stop block once, then allow. Test: `test_tests_on_stop_does_not_block_twice`.
- [ ] T14 Frontend keeps the user's text on model failure. Test: none yet. Checked once by hand in the browser; no automated test.
- [ ] T15 Frontend loading indicator, welcome text and disabled input after completion. Test: none yet.
- [ ] T16 Walkthrough in `prd.md` section 12 passes end to end in the browser. Test: none automated. Ran by hand on 2026-12-22 for domestic, connecting and any-city routes; the run is not yet written to `evidence/`.
- [ ] T17 Fetch MCP server used and recorded. Evidence: `evidence/mcp-proof.md`.
- [ ] T18 Repo skill used in a Copilot session. Evidence: `evidence/skill-used.md`.
