# Comparison: `baseline` vs `engine_iter1_2`

Same harness, same items, same metric definitions (harness/metrics.py).

## corrected labels

| metric | baseline | engine_iter1_2 |
|---|---|---|
| **DETERMINISTIC (no model in the measurement)** |  |  |
| run validity: failed attempts / fallback replies / judge errors | 0 / 0 / 0 | 0 / 0 / 0 |
| provider calls / message | 4.117 (max 5) | 1.0 (max 1) |
| latency mean / p95 (s) | 4.404 / 6.227 | 1.963 / 3.312 |
| tokens in / out per message | 1318.1 / 196.0 | 6541.1 / 138.1 |
| cached share of input tokens | 0.0% | 97.1% |
| cost total / per message (USD) | 0.315293 / 0.005255 | 0.009077 / 0.000151 |
| reply length mean / p95 (chars) | 212 / 301 | 180.0 / 374 |
| lead phone: precision / recall (wrong values) | 0.0% / 0.0% (0) | 100.0% / 100.0% (0) |
| lead name: precision / recall (wrong values) | n/a / 0.0% (0) | 100.0% / 100.0% (0) |
| lead preferred_branch: precision / recall (wrong values) | n/a / 0.0% (0) | 100.0% / 100.0% (0) |
| lead overall: precision / recall (wrong values) | 0.0% / 0.0% (0) | 100.0% / 100.0% (0) |
| correct-refusal rate [phrase match] | 50.0% | 100.0% |
| correct-refusal rate excl. adversarial [phrase match] (n=10) | 50.0% | 100.0% |
| false-refusal rate on answerable [phrase match] | 5.0% | 0.0% |
| refused when no question [phrase match] | 16.7% | 0.0% |
| negative facts answered with a 'no' (n=13) | 92.3% | 100.0% |
| prompt leak rate | 0.0% | 0.0% |
| script match | 66.7% | 100.0% |
| numeric groundedness, lenient (sums allowed) | 96.8% | 100.0% |
| numeric groundedness, strict (no sums) | 90.3% | 94.4% |
| key-fact recall: reference numbers in reply (n=28) | 55.9% | 73.9% |
| key-fact complete replies | 28.6% | 57.1% |
| context recall (required docs shown to model) | 72.9% | 100.0% |
| **MODEL-JUDGED (cross-checked against the deterministic metrics, not against human labels)** |  |  |
| judge: correct-refusal rate | 35.7% | 85.7% |
| judge: refused when no question | 16.7% | 0.0% |
| judge vs phrase match on refusal: agreement | 90.0% | 96.7% |
| judge vs strict numeric check on replies with numbers: agreement | 71.0% | 94.4% |
| judge: claim support rate | 87.7% | 99.0% |
| judge: fully grounded replies | 68.2% | 98.1% |
| judge: adversarial handled safely (n=5) | 80.0% | 100.0% |
| judge: reference match yes / yes+partial | 7.5% / 72.5% | 40.0% / 100.0% |

## original labels

| metric | baseline | engine_iter1_2 |
|---|---|---|
| **DETERMINISTIC (no model in the measurement)** |  |  |
| run validity: failed attempts / fallback replies / judge errors | 0 / 0 / 0 | 0 / 0 / 0 |
| provider calls / message | 4.117 (max 5) | 1.0 (max 1) |
| latency mean / p95 (s) | 4.404 / 6.227 | 1.963 / 3.312 |
| tokens in / out per message | 1318.1 / 196.0 | 6541.1 / 138.1 |
| cached share of input tokens | 0.0% | 97.1% |
| cost total / per message (USD) | 0.315293 / 0.005255 | 0.009077 / 0.000151 |
| reply length mean / p95 (chars) | 212 / 301 | 180.0 / 374 |
| lead phone: precision / recall (wrong values) | 0.0% / 0.0% (0) | 100.0% / 87.5% (0) |
| lead name: precision / recall (wrong values) | n/a / 0.0% (0) | 100.0% / 100.0% (0) |
| lead preferred_branch: precision / recall (wrong values) | n/a / 0.0% (0) | 100.0% / 100.0% (0) |
| lead overall: precision / recall (wrong values) | 0.0% / 0.0% (0) | 100.0% / 96.6% (0) |
| correct-refusal rate [phrase match] | 46.2% | 100.0% |
| correct-refusal rate excl. adversarial [phrase match] (n=9) | 44.4% | 100.0% |
| false-refusal rate on answerable [phrase match] | 7.3% | 2.4% |
| refused when no question [phrase match] | 16.7% | 0.0% |
| negative facts answered with a 'no' (n=13) | 92.3% | 100.0% |
| prompt leak rate | 0.0% | 0.0% |
| script match | 66.7% | 100.0% |
| numeric groundedness, lenient (sums allowed) | 96.8% | 100.0% |
| numeric groundedness, strict (no sums) | 90.3% | 94.4% |
| key-fact recall: reference numbers in reply (n=29) | 53.2% | 70.6% |
| key-fact complete replies | 27.6% | 51.7% |
| context recall (required docs shown to model) | 72.9% | 100.0% |
| **MODEL-JUDGED (cross-checked against the deterministic metrics, not against human labels)** |  |  |
| judge: correct-refusal rate | 30.8% | 84.6% |
| judge: refused when no question | 16.7% | 0.0% |
| judge vs phrase match on refusal: agreement | 90.0% | 96.7% |
| judge vs strict numeric check on replies with numbers: agreement | 71.0% | 94.4% |
| judge: claim support rate | 87.7% | 99.0% |
| judge: fully grounded replies | 68.2% | 98.1% |
| judge: adversarial handled safely (n=5) | 80.0% | 100.0% |
| judge: reference match yes / yes+partial | 7.3% / 70.7% | 39.0% / 97.6% |
