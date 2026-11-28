# llm-idea-space

**Stated context moves an LLM's accessible idea space; prompt language mostly reweights it.**

A pre-registered study of a simple question: when the same language model is asked for an idea in Chinese
instead of English, does it draw from a different *accessible idea space* — and if so, is it the language
that moves the space, or the cultural context the language implies? Four models, two ideation tasks,
6,000 independent single-idea generations, one idea inventory per task built by an LLM judge whose
accuracy was measured on blind human labels, and richness / probability / value estimators borrowed from
ecology (Chao1, Good–Turing coverage, Morisita–Horn). Hypotheses, decision rules, sample sizes and models
were frozen before the main run; every later deviation is dated in the decision log.

Report: [`docs/report.pdf`](docs/report.pdf) (18 pages). Pre-registration: [`docs/preregistration.md`](docs/preregistration.md).
Dated decisions: [`logs/decision_log.md`](logs/decision_log.md).

![Divergence from the English baseline by prompt level, four models, two tasks](results/combined/fig1_divergence_all_models.png)

*Divergence D = 1 − Morisita–Horn from the L0 English cell, by prompt level. L0 replicate = an independent second English
batch (the null baseline); L1 = the same English prompt plus one "for the Chinese context" sentence; L2 = a sentence-by-sentence
Chinese translation of L0. Error bars are bootstrap 95% intervals.*

## Findings

1. **The Chinese prompt reaches a different idea distribution than English (H1).** D(L0, L2) is 0.38–0.94 against
   0.01–0.15 for the English replicate, with the interval of the difference excluding zero in 6 of 6 model × task
   combinations (pre-registered rule ≥ 5 of 6) and in 2 of 2 for the held-out replication model. It is not a
   translation artefact: 100 of 100 back-translated originals are re-identified as themselves by the same
   instruments, and absorbing every Chinese-origin idea into its nearest English idea leaves the result intact.
2. **One English sentence of stated context moves the space more than switching language.** L1 is essentially
   disjoint from L0 (D = 0.94–1.00, Jaccard ≤ 0.07) and D(L2) − D(L1) is negative with an interval excluding zero in
   all eight model × task combinations — the pre-registered "language > context" ordering is reversed everywhere,
   including for the two China-origin models. Semantic maps say why: the context cue *relocates* the probability
   mass to another region of the pooled idea space (centroid shift 0.18–0.41), whereas the Chinese prompt keeps the
   mass in the English region and *reweights* it (0.01–0.09). 100% of L1 outputs mention China-specific users,
   institutions or places; only 0–23% of L2 outputs do.
3. **Richness is model-specific, not language-specific (H3 mixed, 3 of 6).** The Chinese prompt breaks GPT-5.6 Luna's
   severe English mode collapse (6 ideas in 250 English samples → 47 in Chinese) but narrows Gemini and DeepSeek;
   the context cue is as often a trap as a release (Gemini's science/L1 cell is one idea 150 times out of 150).
4. **Value falls under both Chinese-context conditions, and a blind human sees the same drop.** The calibrated judge
   rates L1 and L2 ideas below L0 in 6 of 6 combinations; the analyst's blind gold ratings agree (mostly feasibility).
   The replication adds one qualification: for Qwen3.7-Plus the Chinese prompt raises product value (+0.34) while
   still lowering science value — in the culturally loaded task the *sign* of the value effect follows the model's
   origin, whereas the divergence itself does not.
5. **A methods result.** The pre-registered isotonic calibration of the value judge (a conditional mean, judge–human
   ρ = 0.49 for product) never reaches the "valuable" threshold, so H4 is untestable under the pre-registered rule;
   an exploratory expected-indicator calibration, P(valuable | judge score), is reported side by side and labelled
   as such. The N and P results do not depend on it.

Proposed regularity: *the accessible idea space is selected by the context a prompt states, not by the language it
is written in; translating a prompt changes idea probabilities within the same region, stating a context changes
the region.* Direction held in all four models and both tasks; magnitudes vary by model.

## Design

| | |
|---|---|
| Manipulated factor | prompt level, ordered by how much Chinese context it keys: `L0_en` (English), `L0_en_rep` (independent English replicate — null baseline), `L1_en_cn` (English + one explicit "for the Chinese context" sentence), `L2_zh` (sentence-by-sentence Chinese translation of L0) |
| Tasks | a consumer-product idea (high cultural load); a scientific research idea on AI and human creativity (low cultural load) |
| Generators | GPT-5.6 Luna, Gemini 3.8 Flash, DeepSeek V4.1 Flash (main phase); Qwen3.7-Plus held back as an untouched-data replication |
| Sampling | one idea per call, temperature 1.0, no system prompt, all cells interleaved in one seeded order; 250 completions per product cell (150 + a pre-registered coverage-triggered top-up), 150 per science cell → 4,800 main + 1,200 replication calls through OpenRouter with pinned providers |
| Instruments | translation (zh→en) and value judge: Claude Sonnet 5.5; idea-identity judge: Claude Haiku 4.5 (temperature 0); embeddings: `all-mpnet-base-v2`. Anthropic models are deliberately absent from the generator set |
| Estimators (N–P–V) | **N** bias-corrected Chao1 richness N̂, Good–Turing coverage Ĉ; **P** coverage-adjusted idea probabilities π̂, D = 1 − Morisita–Horn, Jaccard, Spearman ρ over shared ideas, accumulation gain, semantic dispersion and centroid shift; **V** value as a filter: S_V, Q̂_V = Σ z·π̂, N̂_V with assumption-free bounds. Chao-assemblage bootstrap (B = 1000), recentred percentile intervals |
| Pre-registration | v0.2 frozen 2026-09-30, before the main run; post-freeze deviations in its §14 and in the decision log |

**How the instruments were validated.** Idea-identity judge: 144 blind bilingual pair labels (en–en, en–zh, zh–zh)
→ precision 1.00, recall 0.71, F1 0.83 (cosine-only baseline 0.71); all remaining errors are misses, so Chinese
richness is an upper bound and a merge-based lower bound is reported. Value judge: 144 blind human gold ratings
→ Spearman 0.49 (product) / 0.66 (science), with the same bias for English- and Chinese-origin ideas. Back-translation
control (en→zh→en through the identical pipeline): 100/100 re-identified, false-split floor 0. The estimators were
cross-checked against an independent implementation (IdeaSpecies): identical S_obs, f1, f2, N̂, Ĉ, S_V, N̂_V and Q̂_V
for all 24 cells (`results/main/toolkit_runs/`).

## Repository layout

```
config/models.yaml            OpenRouter model ids, pinned providers, prices, roles, per-model overrides
config/design.yaml            levels, tasks, phases, n per cell (+ applied top-up), sampling, dedup and value settings
config/prompts/*.txt          2 tasks × {L0_en, L1_en_cn, L2_zh}   (L0_en_rep reuses L0_en)
scripts/                      the whole pipeline (see "Reproduce")
docs/report.pdf               the report (docs/report.docx is the editable copy)
docs/preregistration.md       frozen hypotheses, metrics, decision rules, design, prompts; §14 deviations
logs/decision_log.md          every decision with its date and reason, from the first draft to the final run
data/raw/<phase>_samples.jsonl              one record per API call: full request, raw response, provider, usage
data/processed/<phase>_<task>_members.csv   every sample → idea id (standard and strict granularity)
data/processed/<phase>_<task>_ideas_*.csv   idea inventories with per-cell counts
data/processed/pilot_label_pairs*           the 144 blind pair labels, their key, judge re-scores
data/processed/main_value_gold_rated.xlsx   the 144 blind gold value ratings and their key
data/processed/<phase>_backtranslation.jsonl back-translation control records
results/<phase>/              cells.csv, comparisons.csv (every number with its 95% interval), ideas_<task>.csv
                              (idea-level table: counts and π̂ per cell, models/levels, origin share, 2-D semantic
                              coordinates, nearest idea, value), summary.md (decision-rule tallies), figures/,
                              value_calibration.json + report, backtranslation_report.md, toolkit_runs/
results/<phase>_<variant>/    robustness variants (below)
results/combined/             four-model figures (main + replication)
```

The large intermediate files (≈ 115 MB: `<phase>_ideas.jsonl` — English representation of every sample with parsed
fields; `<phase>_<task>_pairs_v3.jsonl` — every idea-identity verdict; `<phase>_<task>_emb.npy` — sample
embeddings; `main_values_{en,orig}.jsonl` — value-judge scores) are not tracked in git. They are attached to the
**v1.0 release** as `llm-idea-space-data-v1.0.zip`; unzip it at the repository root and the pipeline finds them in
`data/processed/`. Everything in it is regenerable from `data/raw/` with an API key.

Robustness variants, each in its own results folder: `_prob` (exploratory P(valuable | judge) indicator), `_raw`
(uncorrected judge), `_strict` (strict idea granularity), `_noflag` (truncated / malformed outputs excluded),
`_merge0.85` (Chinese-origin ideas absorbed into the nearest English idea at cosine ≥ 0.85), `_val-orig`
(value judged on the original text instead of the English rendering), `_naiveboot_pctl` (naive bootstrap,
plain percentile intervals — the pre-registration's original wording), `_rep149` (first 150 product samples only,
to check that the top-up batch is exchangeable).

## Reproduce

```bash
pip3 install -r requirements.txt     # requests, pyyaml, python-dotenv, pandas, numpy, openpyxl, sentence-transformers, scipy, matplotlib
```

**A. Re-run the analysis from the frozen data (no API key, minutes).** Download `llm-idea-space-data-v1.0.zip` from
the Releases page, unzip it at the repository root, then:

```bash
python3 scripts/npv.py --phase main                          # results/main/ (pre-registered calibration, B=1000)
python3 scripts/npv.py --phase main --value-mode prob        # exploratory expected valuable indicator
python3 scripts/npv.py --phase main --value-mode raw         # uncorrected judge
python3 scripts/npv.py --phase main --granularity strict
python3 scripts/npv.py --phase main --exclude-flagged
python3 scripts/npv.py --phase main --merge-cosine 0.85
python3 scripts/npv.py --phase main --value-rep orig
python3 scripts/npv.py --phase main --bootstrap-scheme naive --ci percentile
python3 scripts/npv.py --phase main --max-rep 149
python3 scripts/npv.py --phase replication                   # Qwen3.7-Plus, frozen pipeline, calibration map copied from main
python3 scripts/fig_combined.py                              # results/combined/
python3 scripts/export_value_gold.py --phase main --evaluate --workbook main_value_gold_rated.xlsx   # judge–human agreement + calibration map
python3 scripts/export_label_pairs.py --phase pilot --evaluate                                       # judge precision/recall vs the blind labels
python3 scripts/backtranslation.py --phase main --report                                             # back-translation floor
```

**B. Re-run everything from scratch (OpenRouter key, roughly US$50–80 of API credit at autumn-2026 prices).**
`cp .env.example .env` and put your key in `.env` (never commit it). Every step is resumable; re-running a finished
step is a no-op. The model ids and provider pins in `config/models.yaml` are the ones used; providers retire models,
so a later re-run is a new study, not a reproduction.

```bash
python3 scripts/api_check.py --all                 # every model answers the exact sampling request
python3 scripts/budget.py                          # call counts and cost estimate
python3 scripts/sample.py --phase main             # 4,800 calls, interleaved, resumable
python3 scripts/check_runs.py --phase main         # counts, truncation, format, provider pins, reasoning tokens
bash scripts/pipeline.sh main                      # translation → idea inventories → blind pair workbook → value judge
python3 scripts/export_value_gold.py --phase main  # blind gold workbook (rate it without opening the _key.csv)
python3 scripts/export_value_gold.py --phase main --evaluate --workbook main_value_gold_rated.xlsx
python3 scripts/backtranslation.py --phase main && python3 scripts/backtranslation.py --phase main --report
python3 scripts/npv.py --phase main                # + the variants above
python3 scripts/sample.py --phase replication && python3 scripts/check_runs.py --phase replication
bash scripts/pipeline.sh replication
cp results/main/value_calibration.json results/replication/
python3 scripts/npv.py --phase replication
```

`--mock`, `--mock-embed` and `--mock-judge` exercise every script without network access.

| script | role |
|---|---|
| `common.py` | OpenRouter calls (Retry-After, fail-fast on 4xx, stop on account-level errors), JSON parsing, bounded thread pool with a circuit breaker |
| `sample.py` | interleaved independent sampling, provider pinning, per-model overrides, resumable |
| `check_runs.py`, `api_check.py`, `budget.py` | run checks, connectivity, cost |
| `translate.py` | zh→en literal translation, field parsing, format flags |
| `dedup.py` | embeddings + idea-inventory procedure with the identity judge (criteria v3, standard/strict), verdict cache |
| `export_label_pairs.py` | blind pair workbook; `--evaluate` precision/recall by language pair and a cosine-only baseline |
| `value_judge.py` | two-dimension rubric scores, English and original-text passes |
| `export_value_gold.py` | blind gold workbook; `--evaluate` agreement, isotonic calibration, P(valuable \| judge) map |
| `backtranslation.py` | back-translation control and the divergence floor it implies |
| `npv.py` | N–P–V estimators, divergence, semantic breadth, bootstrap intervals, decision-rule tallies, idea tables |
| `figures.py`, `fig_combined.py` | report figures; four-model figures |
| `pipeline.sh` | translation → dedup → pair workbook → value judge for one phase |

## Limitations

One analyst produced the blind labels and gold ratings (a single rater, 144 items each). The idea-identity judge
misses some cross-language matches (recall 0.67 en–zh), so Chinese-cell richness is an upper bound — the
`_merge0.85` variant gives the lower bound. The value judge has moderate resolution (ρ ≈ 0.5–0.66), which is what
makes H4 untestable under the pre-registered threshold. One canonical prompt per level and one context sentence:
the collapse cells show how much a single wording can determine, and the task-load boundary condition did not
replicate across models. Models are comparable by tier label, not by benchmark; the replication rests on a single
model, so its value reversal is itself a single-model observation. See the report's §7 for the full discussion.

## Acknowledgement

The Chao1 estimates were cross-checked against the IdeaSpecies toolkit (github.com/JunoLiusj/IdeaSpecies),
used as an independent implementation.

## License and citation

Code: MIT (see `LICENSE`). Data, figures and the report: CC BY 4.0. Model outputs in `data/` were generated with the
models and settings listed in `config/models.yaml` and are shared for reproducibility.

> Shao, A. (2026). *Stated context moves an LLM's accessible idea space; prompt language mostly reweights it.*
> A pre-registered N–P–V study across four language models. GitHub repository `llm-idea-space`, release v1.0.
