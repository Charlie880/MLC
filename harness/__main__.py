"""Eval harness for the reply engine and the baseline.

The one command (runs baseline and engine, scores both, writes the comparison):
    python -m harness all --judge

Individual steps:
    python -m harness run --system {baseline,baseline_fixed,engine} --name NAME [--judge] [--limit N] [--mock]
    python -m harness score NAME [--judge]       re-score saved outputs (no system calls; judge verdicts are cached)
    python -m harness compare A B                side-by-side of two scored runs
    python -m harness spread RUN1 RUN2 ...       run-to-run variation of one system
    python -m harness retrieval                  retrieval recall@k and cost break-even (no provider calls)
    python -m harness judge-sample NAME          export 25 replies for hand-labelling the judge
    python -m harness judge-agree                judge vs human agreement and Cohen's kappa

--mock exercises the pipeline offline; its numbers are meaningless and mock_* runs are git-ignored.
"""

from __future__ import annotations

import argparse
import json
import sys
import time

from .labels import apply_corrections, load_corrections, load_items
from .paths import ANALYSIS, COMPARISONS, CONVERSATIONS, JUDGE_VALIDATION, RUNS
from .report import compare, score_run, spread

SAMPLE = JUDGE_VALIDATION / "sample.jsonl"


def _read_jsonl(path) -> list[dict]:
    return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]


def cmd_run(args) -> None:
    from .runners import RUNNERS

    items = load_items(CONVERSATIONS)[: args.limit or None]
    run_dir = RUNS / args.name
    run_dir.mkdir(parents=True, exist_ok=True)
    print(f"running {args.system} on {len(items)} items -> {run_dir}")
    t0 = time.perf_counter()
    records, meta = RUNNERS[args.system](items, args.mock)
    meta.update(
        {
            "system": args.system,
            "mock": args.mock,
            "items": len(items),
            "wall_clock_s": round(time.perf_counter() - t0, 1),
            "started": time.strftime("%Y-%m-%d %H:%M:%S"),
        }
    )
    with (run_dir / "outputs.jsonl").open("w", encoding="utf-8", newline="\n") as fh:
        fh.writelines(json.dumps(r, ensure_ascii=False) + "\n" for r in records)
    (run_dir / "run_meta.json").write_text(json.dumps(meta, indent=2), encoding="utf-8")
    (run_dir / "judge.jsonl").unlink(missing_ok=True)  # verdicts belong to the previous outputs
    cmd_score(argparse.Namespace(name=args.name, judge=args.judge))


def cmd_score(args) -> None:
    score_run(RUNS / args.name, args.judge)
    report = RUNS / args.name / "report.md"
    print(report.read_text(encoding="utf-8").split("## Cost and tokens per step")[0])
    print(f"full report: {report}")


def cmd_all(args) -> None:
    prefix = "mock_" if args.mock else ""  # never let an offline run overwrite recorded results
    names = {system: f"{prefix}{system}" for system in ("baseline", "engine")}
    for system, name in names.items():
        cmd_run(argparse.Namespace(system=system, name=name, judge=args.judge, limit=args.limit, mock=args.mock))
    cmd_compare(argparse.Namespace(a=names["baseline"], b=names["engine"]))


def cmd_compare(args) -> None:
    COMPARISONS.mkdir(parents=True, exist_ok=True)
    out = COMPARISONS / f"{args.a}_vs_{args.b}.md"
    print(compare(RUNS / args.a, RUNS / args.b, out))
    print(f"wrote {out}")


def cmd_spread(args) -> None:
    ANALYSIS.mkdir(parents=True, exist_ok=True)
    out = ANALYSIS / f"spread_{args.names[0]}_x{len(args.names)}.md"
    print(spread([RUNS / n for n in args.names], out))
    print(f"wrote {out}")


def cmd_retrieval(args) -> None:
    from .retrieval import run

    ANALYSIS.mkdir(parents=True, exist_ok=True)
    out = ANALYSIS / "retrieval.md"
    text = run(args.engine_run)
    out.write_text(text, encoding="utf-8")
    print(text)
    print(f"wrote {out}")


def cmd_judge_sample(args) -> None:
    from .judge import export_sample

    run_dir = RUNS / args.name
    records = {r["id"]: r for r in _read_jsonl(run_dir / "outputs.jsonl")}
    verdicts = {v["id"]: v for v in _read_jsonl(run_dir / "judge.jsonl") if not v.get("error")}
    items = apply_corrections([it for it in load_items(CONVERSATIONS) if it["id"] in records], load_corrections())
    if SAMPLE.exists() and not args.force:
        sys.exit(f"{SAMPLE} exists (it may hold your hand labels). Use --force to overwrite.")
    export_sample(run_dir, items, records, verdicts, args.n, SAMPLE)
    print(f"wrote {SAMPLE}: fill human_refused / human_all_supported (true/false), then run judge-agree")


def cmd_judge_agree(args) -> None:
    from .judge import agreement

    res = agreement(SAMPLE)
    (JUDGE_VALIDATION / "agreement.json").write_text(json.dumps(res, indent=2), encoding="utf-8")
    print(json.dumps(res, indent=2))


def main() -> None:
    sys.stdout.reconfigure(encoding="utf-8")  # type: ignore[attr-defined]
    ap = argparse.ArgumentParser(
        prog="python -m harness", description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter
    )
    sub = ap.add_subparsers(dest="cmd", required=True)

    p = sub.add_parser("all", help="run baseline and engine, score both, compare")
    p.add_argument("--judge", action="store_true", help="also run the LLM judge (needs JUDGE_MODEL)")
    p.add_argument("--limit", type=int, default=0)
    p.add_argument("--mock", action="store_true")
    p.set_defaults(fn=cmd_all)

    p = sub.add_parser("run", help="run one system over the eval set, then score it")
    p.add_argument("--system", choices=["engine", "baseline", "baseline_fixed"], required=True)
    p.add_argument("--name", required=True, help="results/runs/<name>/")
    p.add_argument("--judge", action="store_true", help="also run the LLM judge (needs JUDGE_MODEL)")
    p.add_argument("--limit", type=int, default=0)
    p.add_argument("--mock", action="store_true")
    p.set_defaults(fn=cmd_run)

    p = sub.add_parser("score", help="re-score saved outputs")
    p.add_argument("name")
    p.add_argument("--judge", action="store_true")
    p.set_defaults(fn=cmd_score)

    p = sub.add_parser("compare", help="side-by-side of two scored runs")
    p.add_argument("a")
    p.add_argument("b")
    p.set_defaults(fn=cmd_compare)

    p = sub.add_parser("spread", help="mean/min/max/stdev of key metrics over repeated runs")
    p.add_argument("names", nargs="+")
    p.set_defaults(fn=cmd_spread)

    p = sub.add_parser("retrieval", help="retrieval recall@k and cost break-even (no provider calls)")
    p.add_argument("--engine-run", default="engine_iter1_2", help="scored engine run to take token counts from")
    p.set_defaults(fn=cmd_retrieval)

    p = sub.add_parser("judge-sample", help="export a sample for hand-labelling")
    p.add_argument("name")
    p.add_argument("--n", type=int, default=25)
    p.add_argument("--force", action="store_true")
    p.set_defaults(fn=cmd_judge_sample)

    p = sub.add_parser("judge-agree", help="judge vs human agreement on the labelled sample")
    p.set_defaults(fn=cmd_judge_agree)

    args = ap.parse_args()
    args.fn(args)


if __name__ == "__main__":
    main()
