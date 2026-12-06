"""Where the harness reads and writes. One place, so the layout is easy to change and to read."""

from engine.config import ROOT

CONVERSATIONS = ROOT / "conversations.jsonl"
RESULTS = ROOT / "results"
RUNS = RESULTS / "runs"  # one folder per run: outputs, judge verdicts, metrics, report, run_meta
COMPARISONS = RESULTS / "comparisons"  # system A vs system B
ANALYSIS = RESULTS / "analysis"  # run-to-run spread, retrieval probe, cost break-even
JUDGE_VALIDATION = RESULTS / "judge_validation"  # hand-labelled sample + agreement
