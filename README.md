# Multilingual reply engine: grounded answers and lead capture in one call

A support-bot reply engine for a small business whose customers write English, Nepali in Devanagari and romanized
Nepali, often in one sentence. Each message gets an answer grounded in the business's knowledge base (or an honest "I
don't know") and lead details captured (name, phone, preferred branch), in **one model call**, with everything that has
a rule done in code. A take-home exercise: the brief is in [`TASK.md`](TASK.md) and [`BRIEF.md`](BRIEF.md);
**decisions, evidence and limits are in [`NOTES.md`](NOTES.md)**.

| measured on 60 labelled messages | baseline | this engine |
|---|---|---|
| model calls per message | 4.12 | **1.0** |
| cost per message / latency p95 | $0.00526 / 6.2 s | **$0.00015 / 3.3 s** |
| lead precision / recall | 0% / 0% | **100% / 100%** |
| correct refusals / script match | 50% / 66.7% | **100% / 100%** |
| replies fully grounded (LLM judge) | 68.2% | **98.1%** |

## Run it

```bash
python -m venv .venv && .venv\Scripts\activate     # macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
copy .env.example .env                              # macOS/Linux: cp; then add OPENAI_API_KEY

python -m harness all --judge                       # the eval: baseline + engine, scored and compared
python -m engine "sauna thamel ma cha ki chhaina?"  # one message through the engine
python -m unittest discover tests
```

Add `--mock` to any `harness` or `engine` command to run offline without a key (placeholder replies, real pipeline).
Other harness commands: `run`, `score`, `compare`, `spread`, `retrieval`; see `python -m harness --help`.

## How it works

```
message + history + lead state
  → preprocess      script / language mode                 code
  → extract_leads   phone (digits, Devanagari, words), branch, validated   code
  → context         whole KB as a cached system prompt     code
  → generate        reply, intent, answerability, name, what to ask, cited docs   1 model call
  → validate        grounded numbers, citations, name      code
  → commit          merge lead, append history             code
```

The KB (~5.5k tokens) fits in a prompt that the provider caches, which gives recall 1.0 at about the cost of
retrieval; lexical retrieval tops out at 0.775 because many Nepali questions are answered only by English documents.
See [`results/analysis/retrieval.md`](results/analysis/retrieval.md).

## Layout

| path | contents |
|---|---|
| `engine/` | the reply engine (nodes, prompts, providers, schemas, state) |
| `harness/` | evaluation: runners, deterministic metrics, LLM judge, reports, retrieval probe |
| `config/` | tenant branch spellings, model prices |
| `results/` | recorded runs, comparisons and analysis, indexed in [`results/README.md`](results/README.md) |
| `tests/` | unit tests for the deterministic extractors |
| `baseline.py`, `kb/`, `conversations.jsonl`, `business_profile.json` | provided with the exercise, unchanged |