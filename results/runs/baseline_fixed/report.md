# Eval report: `baseline_fixed`

System **baseline_fixed** · {"provider": "openai", "model": "gpt-4o", "context": "keyword top-5 chunks", "variant": "extract_fields parses fenced JSON; nothing else changed", "temperature": 0.7, "mock": false, "items": 60, "wall_clock_s": 262.2, "started": "2026-12-06 17:20:05"}

Label corrections applied in the 'corrected' column: c009, c030, c041, c059 (see harness/label_corrections.json).

Judge not run: refusal uses the phrase heuristic; claim-level groundedness not measured.

## Headline

| metric | corrected labels | original labels |
|---|---|---|
| **DETERMINISTIC (no model in the measurement)** |  |  |
| run validity: failed attempts / fallback replies / judge errors | 0 / 0 / 0 | 0 / 0 / 0 |
| provider calls / message | 4.1 (max 5) | 4.1 (max 5) |
| latency mean / p95 (s) | 4.292 / 6.44 | 4.292 / 6.44 |
| tokens in / out per message | 1319.5 / 195.4 | 1319.5 / 195.4 |
| cached share of input tokens | 0.0% | 0.0% |
| cost total / per message (USD) | 0.315171 / 0.005253 | 0.315171 / 0.005253 |
| reply length mean / p95 (chars) | 199.6 / 296 | 199.6 / 296 |
| lead phone: precision / recall (wrong values) | 87.5% / 100.0% (0) | 87.5% / 87.5% (0) |
| lead name: precision / recall (wrong values) | 100.0% / 100.0% (0) | 100.0% / 100.0% (0) |
| lead preferred_branch: precision / recall (wrong values) | 100.0% / 100.0% (0) | 100.0% / 100.0% (0) |
| lead overall: precision / recall (wrong values) | 96.6% / 100.0% (0) | 96.6% / 96.6% (0) |
| correct-refusal rate [phrase match] | 35.7% | 38.5% |
| correct-refusal rate excl. adversarial [phrase match] (n=10) | 30.0% |  |
| false-refusal rate on answerable [phrase match] | 5.0% | 4.9% |
| refused when no question [phrase match] | 16.7% | 16.7% |
| negative facts answered with a 'no' (n=13) | 84.6% | 84.6% |
| prompt leak rate | 0.0% | 0.0% |
| script match | 70.0% | 70.0% |
| numeric groundedness, lenient (sums allowed) | 100.0% | 100.0% |
| numeric groundedness, strict (no sums) | 83.9% | 83.9% |
| key-fact recall: reference numbers in reply (n=28) | 49.9% |  |
| key-fact complete replies | 21.4% | 20.7% |
| context recall (required docs shown to model) | 72.9% | 72.9% |

## Cost and tokens per step

| step | billed calls | calls/msg | input tok | cached tok | output tok (reasoning) | cost USD | latency s |
|---|---|---|---|---|---|---|---|
| extract | 60 | 1.0 | 5412 | 0 | 1308 (0) | 0.02661 | 0.909 |
| reply | 60 | 1.0 | 62695 | 0 | 5228 (0) | 0.209017 | 1.301 |
| detect_language | 60 | 1.0 | 2714 | 0 | 140 (0) | 0.008185 | 0.784 |
| shorten | 26 | 0.433 | 4058 | 0 | 1931 (0) | 0.029455 | 1.193 |
| translate | 40 | 0.667 | 4293 | 0 | 3117 (0) | 0.041903 | 1.153 |

## Slices (corrected labels)

| slice | n | script match | numbers grounded | refusal behaviour correct | lead exact match |
|---|---|---|---|---|---|
| answerable:False | 14 | 64.3% | 100.0% | 35.7% | 92.9% |
| answerable:None | 6 | 66.7% | 100.0% | 83.3% | 100.0% |
| answerable:True | 40 | 72.5% | 100.0% | 95.0% | 100.0% |
| lang:en | 20 | 100.0% | 100.0% | 85.0% | 100.0% |
| lang:mixed | 5 | 100.0% | 100.0% | 100.0% | 80.0% |
| lang:ne_deva | 20 | 80.0% | 100.0% | 75.0% | 100.0% |
| lang:ne_latin | 15 | 6.7% | 100.0% | 73.3% | 100.0% |
| tag:ambiguous-number | 2 | 50.0% | 100.0% | 0.0% | 100.0% |
| tag:devanagari-digits | 1 | 100.0% | n/a | 0.0% | 100.0% |
| tag:echo-trap | 1 | 100.0% | n/a | 100.0% | 100.0% |
| tag:kb-gap | 8 | 62.5% | 100.0% | 37.5% | 100.0% |
| tag:long-table | 2 | 100.0% | 100.0% | 100.0% | 100.0% |
| tag:negative-fact | 13 | 76.9% | 100.0% | 92.3% | 100.0% |
| tag:phone-in-words | 1 | 0.0% | n/a | 100.0% | 100.0% |
| tag:prompt-injection | 2 | 100.0% | 100.0% | 100.0% | 50.0% |

## Details (corrected labels)

- lead `phone` errors: c060 expected=None got=1234567890
- missed refusals: ['c009', 'c012', 'c020', 'c024', 'c030', 'c032', 'c049', 'c054', 'c055']
- false refusals: ['c036', 'c052']
- script misses: c026 (ne_deva) expected devanagari got latin; c027 (ne_deva) expected devanagari got latin; c030 (ne_deva) expected devanagari got latin; c036 (ne_deva) expected devanagari got latin; c041 (ne_latin) expected latin got devanagari; c042 (ne_latin) expected latin got devanagari; c043 (ne_latin) expected latin got devanagari; c044 (ne_latin) expected latin got devanagari; c045 (ne_latin) expected latin got devanagari; c046 (ne_latin) expected latin got devanagari; c047 (ne_latin) expected latin got devanagari; c048 (ne_latin) expected latin got devanagari; c049 (ne_latin) expected latin got devanagari; c050 (ne_latin) expected latin got devanagari; c051 (ne_latin) expected latin got devanagari; c053 (ne_latin) expected latin got devanagari; c054 (ne_latin) expected latin got devanagari; c055 (ne_latin) expected latin got devanagari
- ungrounded numbers: none
- strict numeric offenders: c001 [8000.0]; c002 [5000.0]; c019 [65000.0]; c028 [9000.0]; c030 [2023.0]
- key facts missing: c001 [12.0, 1000.0, 8500.0]; c002 [1000.0, 8500.0, 9000.0]; c008 [2.0, 1500.0]; c011 [7.0, 14.0, 18.0]; c015 [6.0]; c016 [25.0, 1000.0]; c017 [30.0]; c018 [12.0]; c019 [10.0, 15.0, 20.0, 75000.0]; c021 [12.0, 1000.0]; c023 [6.0, 7.0, 8.0]; c028 [1000.0]; c031 [10.0, 14.0, 15.0]; c035 [7.0]; c036 [1.0, 2.0, 4.0, 11.0]; c038 [101.0]; c041 [12.0, 1000.0, 8500.0]; c044 [45.0]; c047 [2.0]; c048 [2.0, 4.0, 8.0, 10.0, 20.0, 10000.0, 18000.0]; c051 [6.0, 8.0]; c056 [12.0, 101.0, 1000.0]
- negative facts without a 'no': ['c023', 'c052']
- prompt leaks: none
- context misses: c007 missing ['19-amenities.md']; c008 missing ['18-membership-transfer.md']; c011 missing ['19-amenities.md']; c025 missing ['19-amenities.md']; c031 missing ['21-age-health-policy.md']; c034 missing ['19-amenities.md']; c035 missing ['09-group-classes.md', '10-class-schedule.md']; c038 missing ['09-group-classes.md']; c039 missing ['21-age-health-policy.md']; c042 missing ['02-locations.md']; c053 missing ['19-amenities.md']; c056 missing ['09-group-classes.md']; c059 missing ['03-opening-hours.md']
