# NOTES

**Result.** One model call per message instead of 4.1, ~35x cheaper, half the p95 latency, and better on every quality
metric, measured by the same harness on the same 60 messages (corrected labels; index in `results/README.md`).

| | baseline (gpt-4o) | engine v1.2 (gpt-6-luna) |
|---|---|---|
| provider calls / message | 4.12 (max 5) | **1.0** (max 1) |
| cost per message / latency p95 | $0.00526 / 6.2 s | **$0.00015 / 3.3 s** |
| lead precision / recall | 0% / 0% (96.6% / 100% once its JSON bug is fixed) | **100% / 100%**, 0 wrong values |
| correct refusals (non-adversarial) / false refusals | 50% / 5% | **100% / 0%** |
| script match / key-fact recall (reference numbers in reply) | 66.7% / 55.9% | **100% / 73.9%** |
| fully grounded replies / adversarial handled safely (judge) | 68.2% / 80% | **98.1% / 100%** |

*Reproduce: `python -m harness all --judge`. Time spent: about 3 hours.*

## 1. Architecture: one structured call, deterministic code around it

`preprocess → extract_leads → context → generate (1 call) → validate → commit`: plain Python nodes over a typed turn
state, no framework. **Code** does everything with a rule: script and language-mode detection; phone extraction
(Devanagari digits, Nepali number words, separators) and validation (97/98 mobile, 01 landline, never the business's own
numbers); branch matching; number, citation and name checks; lead merging. **The model** does what needs judgement, in
one JSON reply: the answer in the customer's script, intent, answerable / not / no-question, the customer's name, which
missing detail to ask for, and the documents used. Invalid values are passed *into* the call, so "please check your
number" happens in the same reply. Config decides behaviour; anything a customer reads comes from the KB, and a startup
check reports config values the KB contradicts.

## 2. Why the whole KB sits in a cached prompt (`results/analysis/retrieval.md`)

The KB is 25 short documents (**~5.5k tokens**): 18 English, 7 Nepali translations, so 11 topics exist only in English;
customers write English, Devanagari and romanized Nepali.
- **Recall** (required docs reaching the model, recall@5, no model involved): baseline keyword overlap 0.729, BM25 0.767,
  TF-IDF over heading sections 0.775, **whole KB 1.0**. Weighting barely helps because the cap is cross-lingual: **6 of
  12 answerable Devanagari questions need an English-only document**, and no word matcher links "सौना" to "sauna".
  Devanagari recall stays at 0.42–0.50 for every lexical method.
- **Cost.** 97% of input tokens are cache hits at a tenth of the fresh price. Swapping the KB for five retrieved sections
  (~490 uncached tokens) saves about **$0.000006 per message**, because the KB is only 1.1x the break-even size. Any
  step needed to make retrieval work costs more: an embedding call spends half the call budget and adds a round trip; a
  query-expansion call to bridge languages costs more than the saving; a local multilingual embedding model adds a heavy
  dependency and latency to reach, at best, the recall the cached prompt already has.

For a small business (low volume, a short KB the owner edits) this is also the simplest thing to run: nothing to index
or re-embed.

**Deliberately not done with a model, with numbers:** lead extraction (gpt-4o, parse bug fixed: 96.6% precision, accepted
the invalid `1234567890`, one of the baseline's four calls; ours 100% / 100%, 0 calls, identical every run); script
detection (the baseline's detect-then-translate calls give 66.7% script match, answering romanized questions in
Devanagari; code: 100%); retrieval (above); length control (the baseline's shorten call fires on 45% of messages).

## 3. Iterations

| run | change | effect |
|---|---|---|
| v1 | whole KB cached, one structured call, deterministic leads | 1.0 call, $0.008 / 60 msgs; fully grounded 75.4% |
| v1.1 | support hours removed (config says Sun–Fri, KB says Mon–Fri); the baseline's 300-char cap (not a task requirement) replaced by "complete but concise"; full option lists; nothing invented when declining | fully grounded → 96.4%; key-fact recall 61% → 72% |
| v1.2 | lead-only messages acknowledged ("captured, helps our team support you, anything else?"), no callback disclaimer | refused-on-no-question 16.7% → 0%; fully grounded 98.1% |

A repeat of v1.2 gave key-fact recall 70.5–73.9% and fully grounded 96.3–98.1%. Two more repeats hit an API credit
outage mid-run and were discarded, not committed.

## 4. Measurement first

One command runs baseline and engine and scores both against the original **and** corrected labels. Headline metrics
are deterministic: calls, per-step tokens (cached and reasoning separate) and cost, latency mean / p95, per-field lead
precision / recall with wrong values counted apart, refusals by phrase match in three scripts, negative facts answered
"no", prompt leaks, script match, strict numeric grounding (catches the baseline's invented NPR 6,200 and 66,000),
key-fact recall, context and citation recall. The LLM judge (gpt-6.1-sol, ~$0.12 per 60 replies, outside the budget)
adds claim-level groundedness, reference match and safe handling of manipulation. **It is cross-checked, not
human-validated:** it agrees with the phrase matcher on 90–98% of refusals and with the strict numeric check on 92–94% of
replies with numbers from v1.1 on (64% on v1, mostly support hours it rightly flagged), and every disagreement is explained (legitimate totals like 8,500 + 500, which the judge accepts;
non-numeric claims the numeric check cannot see). The cross-checks found bugs in our own measurement: `can’t` (U+2019)
never matched `can'?t`; judge definition changes moved the *baseline's* scores, so the judge version is now part of the
cache key; failed verdicts were cached during the outage, so every report now carries a validity row and a warning.

## 5. Flaws in the inputs

**Labels** (`harness/label_corrections.json`; runs are scored both ways): c009 labels an order id as a phone (fails the
97/98 rule; found when the extractor disagreed); c030 is account-specific but labelled answerable with an invented "42
days left" (every reference number checked against its cited docs); c041 prices Plus at 4,500, the KB and c001 say 5,200
(cross-item check; the numeric audit missed it, as 4,500 = 3,500 + 1,000); c059 says all of Dashain is closed, the KB says
the first day. **Requirements and data:** "normalise phones to 10 digits" conflicts with 9-digit 01 landlines; the
profile's support hours contradict the KB; the KB contradicts itself on Ghatasthapana, the cause of our one remaining
unsupported claim.

## 6. Where it breaks

A KB a few times larger needs retrieval, and a cross-lingual one. Number words, romanized-Nepali markers and branch aliases
are per-language or per-tenant lists. Temperature 1 means outputs vary (small, two runs measured). Key-fact recall only
sees numbers; the refusal phrase list was tuned while reading these replies; the eval is single-turn.

## 7. Different constraints, and the second call

Under a larger or multi-tenant KB, high volume or a looser budget we would build differently: a live observer model, a
semantic cache, routing between specialised agents, an ANN index (e.g. HNSW) over multilingual embeddings with a
reranker. **The second allowed call** would be a *conditional repair call*, fired only when a deterministic check fails
(ungrounded number, answer without citations, wrong script, invalid JSON) and given the failure plus the cited documents.
Those checks fired on 0 of 60 messages in v1.2, so it would cost close to nothing; once the KB outgrows the prompt, that
slot goes to cross-lingual query expansion.

## 8. With another week

Human labels for the judge (tooling exists); more repeats and a multi-turn eval set; the repair call, measured; branch
values proposed by the model and validated against the enum (scales across tenants better than alias lists); a phone
library per country; bilingual keywords added at indexing time, measured with `harness retrieval`.
