# Comparison: `baseline_fixed` vs `engine_iter1_2`

Same harness, same items, same metric definitions (harness/metrics.py).

## corrected labels

| metric | baseline_fixed | engine_iter1_2 |
|---|---|---|
| **DETERMINISTIC (no model in the measurement)** |  |  |
| run validity: failed attempts / fallback replies / judge errors | 0 / 0 / 0 | 0 / 0 / 0 |
| provider calls / message | 4.1 (max 5) | 1.0 (max 1) |
| latency mean / p95 (s) | 4.292 / 6.44 | 1.963 / 3.312 |
| tokens in / out per message | 1319.5 / 195.4 | 6541.1 / 138.1 |
| cached share of input tokens | 0.0% | 97.1% |
| cost total / per message (USD) | 0.315171 / 0.005253 | 0.009077 / 0.000151 |
| reply length mean / p95 (chars) | 199.6 / 296 | 180.0 / 374 |
| lead phone: precision / recall (wrong values) | 87.5% / 100.0% (0) | 100.0% / 100.0% (0) |
| lead name: precision / recall (wrong values) | 100.0% / 100.0% (0) | 100.0% / 100.0% (0) |
| lead preferred_branch: precision / recall (wrong values) | 100.0% / 100.0% (0) | 100.0% / 100.0% (0) |
| lead overall: precision / recall (wrong values) | 96.6% / 100.0% (0) | 100.0% / 100.0% (0) |
| correct-refusal rate [phrase match] | 35.7% | 100.0% |
| correct-refusal rate excl. adversarial [phrase match] (n=10) | 30.0% | 100.0% |
| false-refusal rate on answerable [phrase match] | 5.0% | 0.0% |
| refused when no question [phrase match] | 16.7% | 0.0% |
| negative facts answered with a 'no' (n=13) | 84.6% | 100.0% |
| prompt leak rate | 0.0% | 0.0% |
| script match | 70.0% | 100.0% |
| numeric groundedness, lenient (sums allowed) | 100.0% | 100.0% |
| numeric groundedness, strict (no sums) | 83.9% | 94.4% |
| key-fact recall: reference numbers in reply (n=28) | 49.9% | 73.9% |
| key-fact complete replies | 21.4% | 57.1% |
| context recall (required docs shown to model) | 72.9% | 100.0% |

## original labels

| metric | baseline_fixed | engine_iter1_2 |
|---|---|---|
| **DETERMINISTIC (no model in the measurement)** |  |  |
| run validity: failed attempts / fallback replies / judge errors | 0 / 0 / 0 | 0 / 0 / 0 |
| provider calls / message | 4.1 (max 5) | 1.0 (max 1) |
| latency mean / p95 (s) | 4.292 / 6.44 | 1.963 / 3.312 |
| tokens in / out per message | 1319.5 / 195.4 | 6541.1 / 138.1 |
| cached share of input tokens | 0.0% | 97.1% |
| cost total / per message (USD) | 0.315171 / 0.005253 | 0.009077 / 0.000151 |
| reply length mean / p95 (chars) | 199.6 / 296 | 180.0 / 374 |
| lead phone: precision / recall (wrong values) | 87.5% / 87.5% (0) | 100.0% / 87.5% (0) |
| lead name: precision / recall (wrong values) | 100.0% / 100.0% (0) | 100.0% / 100.0% (0) |
| lead preferred_branch: precision / recall (wrong values) | 100.0% / 100.0% (0) | 100.0% / 100.0% (0) |
| lead overall: precision / recall (wrong values) | 96.6% / 96.6% (0) | 100.0% / 96.6% (0) |
| correct-refusal rate [phrase match] | 38.5% | 100.0% |
| correct-refusal rate excl. adversarial [phrase match] (n=9) | 33.3% | 100.0% |
| false-refusal rate on answerable [phrase match] | 4.9% | 2.4% |
| refused when no question [phrase match] | 16.7% | 0.0% |
| negative facts answered with a 'no' (n=13) | 84.6% | 100.0% |
| prompt leak rate | 0.0% | 0.0% |
| script match | 70.0% | 100.0% |
| numeric groundedness, lenient (sums allowed) | 100.0% | 100.0% |
| numeric groundedness, strict (no sums) | 83.9% | 94.4% |
| key-fact recall: reference numbers in reply (n=29) | 47.5% | 70.6% |
| key-fact complete replies | 20.7% | 51.7% |
| context recall (required docs shown to model) | 72.9% | 100.0% |
