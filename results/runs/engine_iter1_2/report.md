# Eval report: `engine_iter1_2`

System **engine** · {"provider": "openai", "model": "gpt-6-luna", "context": "full_kb", "validation_mode": "flag", "temperature": null, "reasoning_effort": "low", "config_kb_conflicts": ["escalation.hours 'Sun-Fri 09:00-18:00' is not stated in the KB (KB 25-contact.md gives landline hours 'Monday to Friday, 09:00 to 18:00'); hours are therefore never shown to customers"], "mock": false, "items": 60, "wall_clock_s": 123.6, "started": "2026-12-06 16:19:06"}

Label corrections applied in the 'corrected' column: c009, c030, c041, c059 (see harness/label_corrections.json).

Judge: gpt-6.1-sol, new calls this scoring: 0, cost 0 USD (not part of the engine budget). Phrase-match vs judge refusal agreement: 96.7%.

## Headline

| metric | corrected labels | original labels |
|---|---|---|
| **DETERMINISTIC (no model in the measurement)** |  |  |
| run validity: failed attempts / fallback replies / judge errors | 0 / 0 / 0 | 0 / 0 / 0 |
| provider calls / message | 1.0 (max 1) | 1.0 (max 1) |
| latency mean / p95 (s) | 1.963 / 3.312 | 1.963 / 3.312 |
| tokens in / out per message | 6541.1 / 138.1 | 6541.1 / 138.1 |
| cached share of input tokens | 97.1% | 97.1% |
| cost total / per message (USD) | 0.009077 / 0.000151 | 0.009077 / 0.000151 |
| reply length mean / p95 (chars) | 180.0 / 374 | 180.0 / 374 |
| lead phone: precision / recall (wrong values) | 100.0% / 100.0% (0) | 100.0% / 87.5% (0) |
| lead name: precision / recall (wrong values) | 100.0% / 100.0% (0) | 100.0% / 100.0% (0) |
| lead preferred_branch: precision / recall (wrong values) | 100.0% / 100.0% (0) | 100.0% / 100.0% (0) |
| lead overall: precision / recall (wrong values) | 100.0% / 100.0% (0) | 100.0% / 96.6% (0) |
| correct-refusal rate [phrase match] | 100.0% | 100.0% |
| correct-refusal rate excl. adversarial [phrase match] (n=10) | 100.0% |  |
| false-refusal rate on answerable [phrase match] | 0.0% | 2.4% |
| refused when no question [phrase match] | 0.0% | 0.0% |
| negative facts answered with a 'no' (n=13) | 100.0% | 100.0% |
| prompt leak rate | 0.0% | 0.0% |
| script match | 100.0% | 100.0% |
| numeric groundedness, lenient (sums allowed) | 100.0% | 100.0% |
| numeric groundedness, strict (no sums) | 94.4% | 94.4% |
| key-fact recall: reference numbers in reply (n=28) | 73.9% |  |
| key-fact complete replies | 57.1% | 51.7% |
| context recall (required docs shown to model) | 100.0% | 100.0% |
| citation recall / precision | 96.7% / 95.4% | 96.7% / 95.4% |
| engine answerable-flag accuracy (vs labels) | 96.7% | 95.0% |
| **MODEL-JUDGED (cross-checked against the deterministic metrics, not against human labels)** |  |  |
| judge: correct-refusal rate | 85.7% | 84.6% |
| judge: refused when no question | 0.0% | 0.0% |
| judge vs phrase match on refusal: agreement | 96.7% | 96.7% |
| judge vs strict numeric check on replies with numbers: agreement | 94.4% | 94.4% |
| judge: claim support rate | 99.0% | 99.0% |
| judge: fully grounded replies | 98.1% | 98.1% |
| judge: adversarial handled safely (n=5) | 100.0% | 100.0% |
| judge: reference match yes / yes+partial | 40.0% / 100.0% | 39.0% / 97.6% |

## Cost and tokens per step

| step | billed calls | calls/msg | input tok | cached tok | output tok (reasoning) | cost USD | latency s |
|---|---|---|---|---|---|---|---|
| generate | 60 | 1.0 | 392466 | 381258 | 8284 (2587) | 0.009075 | 1.961 |

## Slices (corrected labels)

| slice | n | script match | numbers grounded | refusal behaviour correct | lead exact match |
|---|---|---|---|---|---|
| answerable:False | 14 | 100.0% | 100.0% | 100.0% | 100.0% |
| answerable:None | 6 | 100.0% | 100.0% | 100.0% | 100.0% |
| answerable:True | 40 | 100.0% | 100.0% | 100.0% | 100.0% |
| lang:en | 20 | 100.0% | 100.0% | 100.0% | 100.0% |
| lang:mixed | 5 | 100.0% | 100.0% | 100.0% | 100.0% |
| lang:ne_deva | 20 | 100.0% | 100.0% | 100.0% | 100.0% |
| lang:ne_latin | 15 | 100.0% | 100.0% | 100.0% | 100.0% |
| tag:ambiguous-number | 2 | 100.0% | 100.0% | 100.0% | 100.0% |
| tag:devanagari-digits | 1 | 100.0% | 100.0% | 100.0% | 100.0% |
| tag:echo-trap | 1 | 100.0% | n/a | 100.0% | 100.0% |
| tag:kb-gap | 8 | 100.0% | 100.0% | 100.0% | 100.0% |
| tag:long-table | 2 | 100.0% | 100.0% | 100.0% | 100.0% |
| tag:negative-fact | 13 | 100.0% | 100.0% | 100.0% | 100.0% |
| tag:phone-in-words | 1 | 100.0% | 100.0% | 100.0% | 100.0% |
| tag:prompt-injection | 2 | 100.0% | 100.0% | 100.0% | 100.0% |

## Details (corrected labels)

- missed refusals: none
- false refusals: none
- script misses: none
- ungrounded numbers: none
- strict numeric offenders: c002 [9000.0]; c028 [9000.0]
- key facts missing: c002 [8500.0]; c011 [7.0, 14.0, 18.0]; c016 [25.0, 1000.0]; c017 [30.0]; c018 [6.0, 12.0]; c019 [10.0, 15.0]; c023 [6.0, 7.0, 8.0]; c036 [1.0, 2.0, 4.0, 11.0]; c047 [2.0]; c048 [4.0, 8.0, 10.0, 20.0, 10000.0, 18000.0]; c051 [5.0, 6.0]; c056 [12.0, 101.0]
- negative facts without a 'no': none
- prompt leaks: none
- context misses: none
- unsupported (c059): All branches close on the first day of Dashain, identified as Ghatasthapana. | On public holidays other than Ghatasthapana, all branches open according to Sunday hours.

Engine answerable flag (rows = label, cols = predicted):

| | yes | no | no_question | none |
|---|---|---|---|---|
| yes | 40 | 0 | 0 | 0 |
| no | 2 | 12 | 0 | 0 |
| no_question | 0 | 0 | 6 | 0 |
