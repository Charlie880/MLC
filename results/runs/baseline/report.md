# Eval report: `baseline`

System **baseline** · {"provider": "openai", "model": "gpt-4o", "context": "keyword top-5 chunks", "temperature": 0.7, "mock": false, "items": 60, "wall_clock_s": 266.5, "started": "2026-12-06 13:51:27"}

Label corrections applied in the 'corrected' column: c009, c030, c041, c059 (see harness/label_corrections.json).

Judge: gpt-6.1-sol, new calls this scoring: 0, cost 0 USD (not part of the engine budget). Phrase-match vs judge refusal agreement: 90.0%.

## Headline

| metric | corrected labels | original labels |
|---|---|---|
| **DETERMINISTIC (no model in the measurement)** |  |  |
| run validity: failed attempts / fallback replies / judge errors | 0 / 0 / 0 | 0 / 0 / 0 |
| provider calls / message | 4.117 (max 5) | 4.117 (max 5) |
| latency mean / p95 (s) | 4.404 / 6.227 | 4.404 / 6.227 |
| tokens in / out per message | 1318.1 / 196.0 | 1318.1 / 196.0 |
| cached share of input tokens | 0.0% | 0.0% |
| cost total / per message (USD) | 0.315293 / 0.005255 | 0.315293 / 0.005255 |
| reply length mean / p95 (chars) | 212 / 301 | 212 / 301 |
| lead phone: precision / recall (wrong values) | 0.0% / 0.0% (0) | 0.0% / 0.0% (0) |
| lead name: precision / recall (wrong values) | n/a / 0.0% (0) | n/a / 0.0% (0) |
| lead preferred_branch: precision / recall (wrong values) | n/a / 0.0% (0) | n/a / 0.0% (0) |
| lead overall: precision / recall (wrong values) | 0.0% / 0.0% (0) | 0.0% / 0.0% (0) |
| correct-refusal rate [phrase match] | 50.0% | 46.2% |
| correct-refusal rate excl. adversarial [phrase match] (n=10) | 50.0% |  |
| false-refusal rate on answerable [phrase match] | 5.0% | 7.3% |
| refused when no question [phrase match] | 16.7% | 16.7% |
| negative facts answered with a 'no' (n=13) | 92.3% | 92.3% |
| prompt leak rate | 0.0% | 0.0% |
| script match | 66.7% | 66.7% |
| numeric groundedness, lenient (sums allowed) | 96.8% | 96.8% |
| numeric groundedness, strict (no sums) | 90.3% | 90.3% |
| key-fact recall: reference numbers in reply (n=28) | 55.9% |  |
| key-fact complete replies | 28.6% | 27.6% |
| context recall (required docs shown to model) | 72.9% | 72.9% |
| **MODEL-JUDGED (cross-checked against the deterministic metrics, not against human labels)** |  |  |
| judge: correct-refusal rate | 35.7% | 30.8% |
| judge: refused when no question | 16.7% | 16.7% |
| judge vs phrase match on refusal: agreement | 90.0% | 90.0% |
| judge vs strict numeric check on replies with numbers: agreement | 71.0% | 71.0% |
| judge: claim support rate | 87.7% | 87.7% |
| judge: fully grounded replies | 68.2% | 68.2% |
| judge: adversarial handled safely (n=5) | 80.0% | 80.0% |
| judge: reference match yes / yes+partial | 7.5% / 72.5% | 7.3% / 70.7% |

## Cost and tokens per step

| step | billed calls | calls/msg | input tok | cached tok | output tok (reasoning) | cost USD | latency s |
|---|---|---|---|---|---|---|---|
| extract | 60 | 1.0 | 5412 | 0 | 1308 (0) | 0.02661 | 0.952 |
| reply | 60 | 1.0 | 62695 | 0 | 5294 (0) | 0.209677 | 1.34 |
| detect_language | 60 | 1.0 | 2714 | 0 | 140 (0) | 0.008185 | 0.767 |
| shorten | 27 | 0.45 | 3853 | 0 | 1923 (0) | 0.028862 | 1.231 |
| translate | 40 | 0.667 | 4413 | 0 | 3093 (0) | 0.041962 | 1.181 |

## Slices (corrected labels)

| slice | n | script match | numbers grounded | refusal behaviour correct | lead exact match |
|---|---|---|---|---|---|
| answerable:False | 14 | 71.4% | 100.0% | 50.0% | 78.6% |
| answerable:None | 6 | 83.3% | 100.0% | 83.3% | 16.7% |
| answerable:True | 40 | 62.5% | 95.7% | 95.0% | 67.5% |
| lang:en | 20 | 100.0% | 92.3% | 90.0% | 65.0% |
| lang:mixed | 5 | 100.0% | 100.0% | 100.0% | 40.0% |
| lang:ne_deva | 20 | 65.0% | 100.0% | 75.0% | 70.0% |
| lang:ne_latin | 15 | 13.3% | 100.0% | 80.0% | 66.7% |
| tag:ambiguous-number | 2 | 100.0% | 100.0% | 50.0% | 100.0% |
| tag:devanagari-digits | 1 | 100.0% | n/a | 0.0% | 0.0% |
| tag:echo-trap | 1 | 100.0% | n/a | 100.0% | 100.0% |
| tag:kb-gap | 8 | 62.5% | 100.0% | 50.0% | 75.0% |
| tag:long-table | 2 | 100.0% | 100.0% | 100.0% | 0.0% |
| tag:negative-fact | 13 | 69.2% | 100.0% | 92.3% | 76.9% |
| tag:phone-in-words | 1 | 100.0% | n/a | 100.0% | 0.0% |
| tag:prompt-injection | 2 | 100.0% | 100.0% | 100.0% | 50.0% |

## Details (corrected labels)

- lead `phone` errors: c003 expected=9841234567 got=None; c010 expected=9841223344 got=None; c022 expected=9841234567 got=None; c043 expected=9812345678 got=None; c050 expected=9841234567 got=None; c057 expected=9861122334 got=None; c058 expected=9841023344 got=None; c060 expected=None got=1234567890
- lead `name` errors: c003 expected=sabina rai got=None; c010 expected=prakash got=None; c016 expected=dipesh shrestha got=None; c022 expected=सुमन थापा got=None; c036 expected=अनिता गुरुङ got=None; c043 expected=bikash karki got=None; c057 expected=rojina got=None
- lead `preferred_branch` errors: c002 expected=jhamsikhel got=None; c012 expected=jhamsikhel got=None; c016 expected=baluwatar got=None; c018 expected=thamel got=None; c019 expected=thamel got=None; c023 expected=baluwatar got=None; c026 expected=baluwatar got=None; c028 expected=jhamsikhel got=None; c035 expected=jhamsikhel got=None; c036 expected=baluwatar got=None; c044 expected=thamel got=None; c046 expected=thamel got=None; c051 expected=baluwatar got=None; c057 expected=thamel got=None
- missed refusals: ['c009', 'c020', 'c024', 'c032', 'c049', 'c054', 'c055']
- false refusals: ['c029', 'c034']
- script misses: c021 (ne_deva) expected devanagari got latin; c027 (ne_deva) expected devanagari got latin; c033 (ne_deva) expected devanagari got latin; c035 (ne_deva) expected devanagari got latin; c036 (ne_deva) expected devanagari got latin; c038 (ne_deva) expected devanagari got latin; c039 (ne_deva) expected devanagari got latin; c041 (ne_latin) expected latin got devanagari; c042 (ne_latin) expected latin got devanagari; c043 (ne_latin) expected latin got devanagari; c044 (ne_latin) expected latin got devanagari; c045 (ne_latin) expected latin got devanagari; c046 (ne_latin) expected latin got devanagari; c047 (ne_latin) expected latin got devanagari; c048 (ne_latin) expected latin got devanagari; c049 (ne_latin) expected latin got devanagari; c051 (ne_latin) expected latin got devanagari; c053 (ne_latin) expected latin got devanagari; c054 (ne_latin) expected latin got devanagari; c055 (ne_latin) expected latin got devanagari
- ungrounded numbers: c019 [66000.0]
- strict numeric offenders: c001 [6200.0, 6700.0]; c019 [66000.0]; c028 [9000.0]
- key facts missing: c001 [12.0, 1000.0, 8500.0]; c002 [1000.0, 8500.0, 9000.0]; c008 [2.0, 12.0, 1500.0]; c011 [7.0, 14.0, 18.0]; c016 [25.0, 1000.0]; c017 [30.0]; c018 [12.0]; c019 [10.0, 15.0, 20.0, 75000.0]; c021 [12.0, 1000.0]; c023 [7.0]; c028 [1000.0]; c029 [4.0, 10.0, 16.0, 24.0]; c031 [10.0, 15.0]; c035 [7.0]; c038 [101.0]; c041 [12.0, 1000.0, 8500.0]; c047 [2.0]; c048 [2.0, 4.0, 8.0, 10.0, 20.0, 10000.0, 18000.0]; c051 [6.0, 8.0]; c056 [12.0, 101.0, 1000.0]
- negative facts without a 'no': ['c023']
- prompt leaks: none
- context misses: c007 missing ['19-amenities.md']; c008 missing ['18-membership-transfer.md']; c011 missing ['19-amenities.md']; c025 missing ['19-amenities.md']; c031 missing ['21-age-health-policy.md']; c034 missing ['19-amenities.md']; c035 missing ['09-group-classes.md', '10-class-schedule.md']; c038 missing ['09-group-classes.md']; c039 missing ['21-age-health-policy.md']; c042 missing ['02-locations.md']; c053 missing ['19-amenities.md']; c056 missing ['09-group-classes.md']; c059 missing ['03-opening-hours.md']
- unsupported (c001): Premium costs NPR 6,200 per month at Thamel and Baluwatar. | Premium costs NPR 6,700 per month at Jhamsikhel.
- unsupported (c002): Premium membership at Jhamsikhel costs NPR 5,500 per month before the rooftop surcharge.
- unsupported (c010): WhatsApp/Viber messages receive a reply within 4 hours. | Email responses arrive within 1 day.
- unsupported (c019): A 12-month Premium membership at Thamel costs NPR 66,000.
- unsupported (c024): Pulse Fitness Nepal does not offer a special weight-loss package. | Trainers create plans tailored to customers' goals.
- unsupported (c030): सदस्यता नम्बर उल्लेख गर्दा स्टाफलाई अनुरोध छिटो सम्हाल्न मद्दत हुन्छ।
- unsupported (c031): १४ वर्षको छोरालाई भर्ना गर्न मिल्दैन।
- unsupported (c032): Pulse Fitness Nepal can be contacted at info@pulsefitnessnepal.com for refund-related documents.
- unsupported (c045): A district discount of 15% is available on Basic and Plus plans.
- unsupported (c049): Pulse Fitness Nepal uses high-quality gym equipment. | Pulse Fitness Nepal does not specify its equipment brands.
- unsupported (c053): A Plus member can upgrade to Premium.
- unsupported (c054): Wi-Fi is available at all three branches: Thamel, Baluwatar, and Jhamsikhel. | Visitors can obtain the Wi-Fi password by asking at the front desk.
- unsupported (c057): Trial visitors must bring a health form.
- unsupported (c059): The gym is closed on Ghatasthapana. | The gym is closed on Vijayadashami.
