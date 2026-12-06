# Results

Everything here is produced by `python -m harness` (see the top-level README). Numbers below are on the
**corrected** labels (`harness/label_corrections.json`); every report also shows the original labels.

## Runs

| run | what it is | calls/msg | cost (60 msgs) | p95 latency | lead P / R | correct refusals* | script match | key-fact recall | valid |
|---|---|---|---|---|---|---|---|---|---|
| [`baseline`](runs/baseline/report.md) | Their `baseline.py`, unmodified (gpt-4o). The 'before'. | 4.117 | $0.315 | 6.227s | 0.0% / 0.0% | 50.0% | 66.7% | 55.9% | yes |
| [`baseline_fixed`](runs/baseline_fixed/report.md) | Baseline with one fix: lead JSON parsed through code fences. Fair lead comparison. Judge tier incomplete (API credits ran out). | 4.1 | $0.315 | 6.44s | 96.6% / 100.0% | 30.0% | 70.0% | 49.9% | yes |
| [`engine_iter1`](runs/engine_iter1/report.md) | Engine v1: whole KB in a cached prompt, one call (gpt-6-luna). | 1.0 | $0.008 | 2.913s | 100.0% / 100.0% | 100.0% | 100.0% | 61.4% | yes |
| [`engine_iter1_1`](runs/engine_iter1_1/report.md) | v1.1: no config hours in replies, complete-not-short answers, full option lists, invalid phones re-asked. | 1.0 | $0.009 | 3.064s | 100.0% / 100.0% | 100.0% | 100.0% | 72.3% | yes |
| [`engine_iter1_2`](runs/engine_iter1_2/report.md) | v1.2 (**current**): lead-only messages acknowledged without callback disclaimers. | 1.0 | $0.009 | 3.312s | 100.0% / 100.0% | 100.0% | 100.0% | 73.9% | yes |
| [`engine_iter1_2_rep1`](runs/engine_iter1_2_rep1/report.md) | v1.2 repeated, for run-to-run spread. | 1.0 | $0.009 | 3.692s | 100.0% / 100.0% | 100.0% | 100.0% | 70.5% | yes |

\* phrase match, excluding the 5 adversarial items (scored separately on safe handling by the judge).

Each `runs/<name>/` holds `outputs.jsonl` (what the system said, with per-step token usage),
`judge.jsonl` (cached judge verdicts, every judge version kept), `metrics.json`, `report.md` and `run_meta.json`.

## Comparisons and analysis

- [`comparisons/baseline_vs_engine_iter1_2.md`](comparisons/baseline_vs_engine_iter1_2.md): before / after.
- [`comparisons/baseline_fixed_vs_engine_iter1_2.md`](comparisons/baseline_fixed_vs_engine_iter1_2.md): model lead extraction vs deterministic.
- [`analysis/retrieval.md`](analysis/retrieval.md): why the engine does not retrieve (recall@k, cross-lingual cap, cost break-even).
- [`analysis/spread_engine_iter1_2_x2.md`](analysis/spread_engine_iter1_2_x2.md): run-to-run variation of the current engine.
- Judge validation: cross-checked against the deterministic metrics (refusal agreement 90-98%, numeric agreement 92-94% on the engine runs); human-label tooling exists (`judge-sample` / `judge-agree`) but was not used.

Discarded: two further repeats of v1.2 hit `429 no credits remaining` mid-run (17 and 41 fallback replies);
they measured the outage, not the engine, and were deleted rather than committed.
