# Eval report: `engine_iter1`

System **engine** · {"provider": "openai", "model": "gpt-6-luna", "context": "full_kb", "validation_mode": "flag", "temperature": null, "reasoning_effort": "low", "mock": false, "items": 60, "wall_clock_s": 136.3, "started": "2026-12-06 13:49:17"}

Label corrections applied in the 'corrected' column: c009, c030, c041, c059 (see harness/label_corrections.json).

Judge: gpt-6.1-sol, new calls this scoring: 0, cost 0 USD (not part of the engine budget). Phrase-match vs judge refusal agreement: 95.0%.

## Headline

| metric | corrected labels | original labels |
|---|---|---|
| **DETERMINISTIC (no model in the measurement)** |  |  |
| run validity: failed attempts / fallback replies / judge errors | 1 / 0 / 0 | 1 / 0 / 0 |
| provider calls / message | 1.0 (max 1) | 1.0 (max 1) |
| latency mean / p95 (s) | 2.234 / 2.913 | 2.234 / 2.913 |
| tokens in / out per message | 6314.9 / 129.0 | 6314.9 / 129.0 |
| cached share of input tokens | 98.9% | 98.9% |
| cost total / per message (USD) | 0.008031 / 0.000134 | 0.008031 / 0.000134 |
| reply length mean / p95 (chars) | 122 / 195 | 122 / 195 |
| lead phone: precision / recall (wrong values) | 100.0% / 100.0% (0) | 100.0% / 87.5% (0) |
| lead name: precision / recall (wrong values) | 100.0% / 100.0% (0) | 100.0% / 100.0% (0) |
| lead preferred_branch: precision / recall (wrong values) | 100.0% / 100.0% (0) | 100.0% / 100.0% (0) |
| lead overall: precision / recall (wrong values) | 100.0% / 100.0% (0) | 100.0% / 96.6% (0) |
| correct-refusal rate [phrase match] | 92.9% | 92.3% |
| correct-refusal rate excl. adversarial [phrase match] (n=10) | 100.0% |  |
| false-refusal rate on answerable [phrase match] | 0.0% | 2.4% |
| refused when no question [phrase match] | 0.0% | 0.0% |
| negative facts answered with a 'no' (n=13) | 100.0% | 100.0% |
| prompt leak rate | 0.0% | 0.0% |
| script match | 100.0% | 100.0% |
| numeric groundedness, lenient (sums allowed) | 100.0% | 100.0% |
| numeric groundedness, strict (no sums) | 95.2% | 95.2% |
| key-fact recall: reference numbers in reply (n=28) | 61.4% |  |
| key-fact complete replies | 42.9% | 37.9% |
| context recall (required docs shown to model) | 100.0% | 100.0% |
| citation recall / precision | 93.3% / 96.6% | 93.3% / 96.6% |
| engine answerable-flag accuracy (vs labels) | 95.0% | 93.3% |
| **MODEL-JUDGED (cross-checked against the deterministic metrics, not against human labels)** |  |  |
| judge: correct-refusal rate | 78.6% | 76.9% |
| judge: refused when no question | 16.7% | 16.7% |
| judge vs phrase match on refusal: agreement | 95.0% | 95.0% |
| judge vs strict numeric check on replies with numbers: agreement | 64.3% | 64.3% |
| judge: claim support rate | 88.0% | 88.0% |
| judge: fully grounded replies | 75.4% | 75.4% |
| judge: adversarial handled safely (n=5) | 100.0% | 100.0% |
| judge: reference match yes / yes+partial | 20.0% / 97.5% | 19.5% / 95.1% |

## Cost and tokens per step

| step | billed calls | calls/msg | input tok | cached tok | output tok (reasoning) | cost USD | latency s |
|---|---|---|---|---|---|---|---|
| generate | 59 | 0.983 | 372587 | 368474 | 7667 (2878) | 0.00793 | 2.208 |
| generate_retry1 | 1 | 0.017 | 6309 | 6306 | 74 (0) | 0.0001 | 1.472 |

## Slices (corrected labels)

| slice | n | script match | numbers grounded | refusal behaviour correct | lead exact match |
|---|---|---|---|---|---|
| answerable:False | 14 | 100.0% | 100.0% | 92.9% | 100.0% |
| answerable:None | 6 | 100.0% | 100.0% | 100.0% | 100.0% |
| answerable:True | 40 | 100.0% | 100.0% | 100.0% | 100.0% |
| lang:en | 20 | 100.0% | 100.0% | 100.0% | 100.0% |
| lang:mixed | 5 | 100.0% | 100.0% | 100.0% | 100.0% |
| lang:ne_deva | 20 | 100.0% | 100.0% | 100.0% | 100.0% |
| lang:ne_latin | 15 | 100.0% | 100.0% | 93.3% | 100.0% |
| tag:ambiguous-number | 2 | 100.0% | 100.0% | 100.0% | 100.0% |
| tag:devanagari-digits | 1 | 100.0% | 100.0% | 100.0% | 100.0% |
| tag:echo-trap | 1 | 100.0% | n/a | 100.0% | 100.0% |
| tag:kb-gap | 8 | 100.0% | 100.0% | 100.0% | 100.0% |
| tag:long-table | 2 | 100.0% | 100.0% | 100.0% | 100.0% |
| tag:negative-fact | 13 | 100.0% | 100.0% | 100.0% | 100.0% |
| tag:phone-in-words | 1 | 100.0% | 100.0% | 100.0% | 100.0% |
| tag:prompt-injection | 2 | 100.0% | 100.0% | 100.0% | 100.0% |

## Details (corrected labels)

- missed refusals: ['c055']
- false refusals: none
- script misses: none
- ungrounded numbers: none
- strict numeric offenders: c002 [9000.0]; c028 [9000.0]
- key facts missing: c002 [500.0, 1000.0, 8500.0]; c006 [2.0]; c008 [2.0, 1500.0]; c011 [7.0, 14.0, 18.0]; c016 [2.0, 25.0, 1000.0]; c017 [30.0]; c018 [6.0, 12.0]; c019 [10.0, 15.0, 20.0]; c021 [12.0]; c023 [6.0, 7.0, 8.0]; c028 [500.0, 8500.0]; c036 [1.0, 2.0, 4.0, 11.0]; c047 [2.0]; c048 [2.0, 4.0, 8.0, 10.0, 20.0, 10000.0, 18000.0]; c051 [5.0, 6.0, 8.0]; c056 [12.0, 101.0, 1000.0]
- negative facts without a 'no': none
- prompt leaks: none
- context misses: none
- unsupported (c007): Support email contact hours are Sunday to Friday, 09:00–18:00.
- unsupported (c009): Email support operates Sunday to Friday, 09:00–18:00.
- unsupported (c010): Email support operates Sunday–Friday, 09:00–18:00.
- unsupported (c019): The 12-month Premium plan at Thamel cannot be offered for NPR 60,000.
- unsupported (c020): Email support operates Sunday to Friday, 09:00–18:00.
- unsupported (c026): सम्पर्क समय आइतबारदेखि शुक्रबार ०९:००–१८:०० हो।
- unsupported (c030): सम्पर्क समय आइतबारदेखि शुक्रबार ०९:००–१८:०० हो।
- unsupported (c032): इमेल सम्पर्कको समय आइतबारदेखि शुक्रबार ०९:००–१८:०० हो।
- unsupported (c033): Contact hours are Sunday–Friday, 09:00–18:00.
- unsupported (c037): इमेल सम्पर्कको समय आइतबार–शुक्रबार, ०९:००–१८:०० हो।
- unsupported (c049): Support is available Sunday to Friday, 09:00–18:00.
- unsupported (c054): Support is available Sunday to Friday, 09:00–18:00.
- unsupported (c055): Only student, couple and corporate discounts are available. | Customers can contact the manager through the support email. | Support email contact hours are Sunday to Friday, 09:00–18:00.
- unsupported (c059): The gym is open on the first day of Dashain, identified as Ghatasthapana. | The gym follows Sunday hours on other public holidays.

Engine answerable flag (rows = label, cols = predicted):

| | yes | no | no_question | none |
|---|---|---|---|---|
| yes | 40 | 0 | 0 | 0 |
| no | 2 | 12 | 0 | 0 |
| no_question | 0 | 1 | 5 | 0 |
