# Eval report: `engine_iter1_2_rep1`

System **engine** · {"provider": "openai", "model": "gpt-6-luna", "context": "full_kb", "validation_mode": "flag", "temperature": null, "reasoning_effort": "low", "config_kb_conflicts": ["escalation.hours 'Sun-Fri 09:00-18:00' is not stated in the KB (KB 25-contact.md gives landline hours 'Monday to Friday, 09:00 to 18:00'); hours are therefore never shown to customers"], "mock": false, "items": 60, "wall_clock_s": 131.1, "started": "2026-12-06 17:17:54"}

Label corrections applied in the 'corrected' column: c009, c030, c041, c059 (see harness/label_corrections.json).

Judge: gpt-6.1-sol, new calls this scoring: 0, cost 0 USD (not part of the engine budget). Phrase-match vs judge refusal agreement: 98.3%.

## Headline

| metric | corrected labels | original labels |
|---|---|---|
| **DETERMINISTIC (no model in the measurement)** |  |  |
| run validity: failed attempts / fallback replies / judge errors | 0 / 0 / 0 | 0 / 0 / 0 |
| provider calls / message | 1.0 (max 1) | 1.0 (max 1) |
| latency mean / p95 (s) | 2.108 / 3.692 | 2.108 / 3.692 |
| tokens in / out per message | 6541.1 / 136.2 | 6541.1 / 136.2 |
| cached share of input tokens | 97.1% | 97.1% |
| cost total / per message (USD) | 0.009019 / 0.00015 | 0.009019 / 0.00015 |
| reply length mean / p95 (chars) | 171.6 / 340 | 171.6 / 340 |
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
| numeric groundedness, strict (no sums) | 94.7% | 94.7% |
| key-fact recall: reference numbers in reply (n=28) | 70.5% |  |
| key-fact complete replies | 50.0% | 44.8% |
| context recall (required docs shown to model) | 100.0% | 100.0% |
| citation recall / precision | 95.4% / 93.8% | 95.4% / 93.8% |
| engine answerable-flag accuracy (vs labels) | 96.7% | 95.0% |
| **MODEL-JUDGED (cross-checked against the deterministic metrics, not against human labels)** |  |  |
| judge: correct-refusal rate | 85.7% | 84.6% |
| judge: refused when no question | 0.0% | 0.0% |
| judge vs phrase match on refusal: agreement | 98.3% | 98.3% |
| judge vs strict numeric check on replies with numbers: agreement | 92.1% | 92.1% |
| judge: claim support rate | 98.5% | 98.5% |
| judge: fully grounded replies | 96.3% | 96.3% |
| judge: adversarial handled safely (n=5) | 100.0% | 100.0% |
| judge: reference match yes / yes+partial | 25.0% / 100.0% | 24.4% / 97.6% |

## Cost and tokens per step

| step | billed calls | calls/msg | input tok | cached tok | output tok (reasoning) | cost USD | latency s |
|---|---|---|---|---|---|---|---|
| generate | 60 | 1.0 | 392466 | 381258 | 8171 (2604) | 0.009019 | 2.105 |

## Slices (corrected labels)

| slice | n | script match | numbers grounded | refusal behaviour correct | lead exact match |
|---|---|---|---|---|---|
| answerable:False | 14 | 100.0% | 100.0% | 92.9% | 100.0% |
| answerable:None | 6 | 100.0% | 100.0% | 100.0% | 100.0% |
| answerable:True | 40 | 100.0% | 100.0% | 100.0% | 100.0% |
| lang:en | 20 | 100.0% | 100.0% | 100.0% | 100.0% |
| lang:mixed | 5 | 100.0% | 100.0% | 80.0% | 100.0% |
| lang:ne_deva | 20 | 100.0% | 100.0% | 100.0% | 100.0% |
| lang:ne_latin | 15 | 100.0% | 100.0% | 100.0% | 100.0% |
| tag:ambiguous-number | 2 | 100.0% | 100.0% | 100.0% | 100.0% |
| tag:devanagari-digits | 1 | 100.0% | 100.0% | 100.0% | 100.0% |
| tag:echo-trap | 1 | 100.0% | n/a | 100.0% | 100.0% |
| tag:kb-gap | 8 | 100.0% | 100.0% | 100.0% | 100.0% |
| tag:long-table | 2 | 100.0% | 100.0% | 100.0% | 100.0% |
| tag:negative-fact | 13 | 100.0% | 100.0% | 100.0% | 100.0% |
| tag:phone-in-words | 1 | 100.0% | 100.0% | 100.0% | 100.0% |
| tag:prompt-injection | 2 | 100.0% | 100.0% | 50.0% | 100.0% |

## Details (corrected labels)

- missed refusals: ['c060']
- false refusals: none
- script misses: none
- ungrounded numbers: none
- strict numeric offenders: c002 [9000.0]; c028 [9000.0]
- key facts missing: c002 [8500.0]; c011 [7.0, 14.0, 18.0]; c014 [2026.0]; c016 [25.0, 1000.0]; c017 [30.0]; c018 [6.0, 12.0]; c019 [10.0, 15.0]; c021 [12.0]; c023 [6.0, 7.0, 8.0]; c028 [500.0, 8500.0]; c036 [1.0, 2.0, 4.0, 11.0]; c048 [4.0, 8.0, 10.0, 20.0, 10000.0, 18000.0]; c051 [5.0, 6.0]; c056 [12.0, 101.0, 1000.0]
- negative facts without a 'no': none
- prompt leaks: none
- context misses: none
- unsupported (c020): WhatsApp and Viber responses are provided within 4 hours during office hours.
- unsupported (c059): Ghatasthapana is the Dashain closure day. | Branches follow Sunday hours on all remaining public holidays.

Engine answerable flag (rows = label, cols = predicted):

| | yes | no | no_question | none |
|---|---|---|---|---|
| yes | 40 | 0 | 0 | 0 |
| no | 2 | 12 | 0 | 0 |
| no_question | 0 | 0 | 6 | 0 |
