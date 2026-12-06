"""Send one message through the engine and print what it decided. Evaluation lives in `python -m harness`.

python -m engine "sauna thamel ma cha ki chhaina?"
python -m engine "My name is Sita, 98-41-22-33-44" --mock      # offline, placeholder reply
"""

from __future__ import annotations

import argparse
import json
import sys

from .config import Settings
from .pipeline import Engine
from .schemas import InboundMessage


def main() -> None:
    sys.stdout.reconfigure(encoding="utf-8")  # type: ignore[attr-defined]
    ap = argparse.ArgumentParser(
        prog="python -m engine", description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter
    )
    ap.add_argument("message")
    ap.add_argument("--mock", action="store_true", help="offline provider, no API key")
    args = ap.parse_args()

    result = Engine(Settings.from_env(mock=args.mock)).handle(
        InboundMessage(conversation_id="cli", message=args.message)
    )
    print(result.reply, end="\n\n")
    print(
        json.dumps(
            {
                "lead": result.lead_fields.model_dump(),
                "script_in": result.script_in,
                "lang_mode": result.lang_mode_pred,
                "intent": result.intent,
                "answerable": result.answerable,
                "cited": result.used_doc_ids,
                "issues": [i.model_dump() for i in result.issues],
                "calls": result.provider_calls,
                "latency_s": result.latency_s,
                "cost_usd": result.cost_usd,
                "tokens": [
                    {k: s.model_dump()[k] for k in ("step", "input_tokens", "cached_input_tokens", "output_tokens")}
                    for s in result.steps
                ],
            },
            ensure_ascii=False,
            indent=2,
        )
    )


if __name__ == "__main__":
    main()
