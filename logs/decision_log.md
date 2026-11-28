# Decision Log — Prompt language and the accessible idea space

Analyst: Alan. Hypothesis direction chosen from the analyst's own bilingual use of LLMs.
AI assistant (Claude) used for design discussion, scripting and document drafting.

---

## 2026-09-21
- Project brief received. Deliverables: report, idea-level table, N/P/V
  summary with figures + one robustness check, reproducibility package.

## 2026-09-29
- **Direction chosen:** "prompt language selects the accessible idea space" (Chinese vs English),
  over three alternatives considered (temperature buys paraphrase not paradigms; alignment
  compresses space across model generations; fluency-biased value judges). Reason: it draws on the
  analyst's own bilingual experience, is unlikely to be duplicated by others working from the same brief, and maps cleanly
  onto N (complementary richness), P (probability shift) and V (valuable complementarity).
- Framework agreed: mechanism M-language vs M-context, H1–H4, competing explanations C1–C3,
  cultural-load moderator, three ordered prompt levels + an en–en replicate baseline.

## 2026-09-30
- **Infrastructure:** all models called through OpenRouter (single key). Open-weight models are
  pinned to their official host (`provider.only`, `allow_fallbacks=false`) and the served provider is
  logged per call; `check_runs.py` flags mismatches. Reason for pinning: sampling distributions are
  the measured quantity; third-party hosts may differ in quantization/serving.
- **Model set (OpenRouter ids and listed prices, USD/1M in/out, checked 2026-09-30):**
  generators `openai/gpt-5.6-luna` (0.20/1.20), `google/gemini-3.8-flash` (0.75/3.75, promo to
  2026-12-31), `deepseek/deepseek-v4.1-flash` (0.30/1.20); replication `qwen/qwen3.7-plus`
  (0.32/1.28); judges `anthropic/claude-sonnet-5.5` (2/10) for value + translation,
  `anthropic/claude-haiku-4.5` (1/5) for dedup adjudication. Anthropic kept out of the generator set
  to avoid judge self-preference. `openai/gpt-6-luna` appeared on OpenRouter the same day; decision
  on 5.6 vs 6 deferred to the pilot — whichever is chosen is frozen and recorded here.
- **Sampling condition:** temperature 1.0, top_p 1.0, max_tokens 500, reasoning disabled (unified
  `reasoning: {enabled: false}`; pilot must confirm 0 reasoning tokens per model), one idea per
  call, no system prompt. Interleaving seed 20260930.
- **Prompts drafted** (`config/prompts/`): science task mirrors the project's Study 3 framing
  ("AI and human creativity", Purpose/Method). Product task prompt is a **placeholder** — to be
  replaced by the project's official Study 2 prompt if available (pending: Alan to confirm). L1 adds
  exactly one context sentence; L2 is a sentence-by-sentence Chinese translation of L0. Length caps:
  120 English words ≈ 200 Chinese characters (comparability to be checked in the pilot via mean
  output tokens).
- **Pre-registration v0.1 drafted** (`docs/preregistration_v0.1.md`) — not frozen.
- **Budget estimate** (`scripts/budget.py`): generation ≈ $3.5 for all phases; downstream
  dedup adjudication is the main cost (≈ $40–80).
- Open: (1) product-task prompt source; (2) n per cell after pilot; (3) GPT 5.6 vs 6 Luna;
  (4) embedding model choice for dedup (local, fixed version).

## 2026-09-30 (pilot)
- **Pilot run:** GPT-5.6 Luna, 8 cells × 30, 237/240 ok. Failures = 3 × HTTP 429
  (OpenRouter new-account RPM limit); sampler now honours Retry-After and defaults to 2 workers.
  Served provider OpenAI for 237/237 (the model is also hosted by Azure/Bedrock on OpenRouter, so the
  pin matters); served snapshot exposed in error text: `gpt-5.6-luna-20260709`.
- **Finding 1 — mode collapse:** product/L0_en 30/30 and L0_en_rep 29/30 titled "PantryPilot";
  product/L2_zh 15 distinct titles; science/L0_en 27 titles on one theme; science/L2_zh 23 titles,
  different framing. **Decision (Alan):** keep one canonical prompt per level (no paraphrase set);
  report the collapse as a finding; ρ (H2) only where ≥ 5 shared ideas (prereg §7.5).
- **Finding 2 — language switching:** 35% of product/L1_en_cn replies in Chinese, 0% in science.
  **Decision:** add symmetric output-language instruction to all six prompts. Pilot excluded from main.
- **Decision (Alan):** the custom product prompt is the final product task (not the project's Study 2
  prompt).
- **n = 150 per cell frozen** (pilot singleton rates: product/L2_zh f1=9, f2=2 at n=30 → Chao1≈27,
  C=0.70). Top-up rule pre-registered: any cell with C < 0.60 after dedup → all cells of that task to 250.
- **Provider pins updated:** gemini → `google-ai-studio` (page lists AI Studio and Vertex);
  deepseek → `deepseek` (page lists 30 hosts; official price $0.15/$0.60); qwen → `alibaba`
  (single host "Alibaba Cloud Int.", slug to be confirmed on first call). GPT-5.6 Luna frozen (GPT-6 Luna
  not adopted: stability over the sampling window).
- **Pipeline built and mock-tested:** translate.py (zh→en literal, CJK share > 0.30), dedup.py
  (all-mpnet-base-v2 embeddings, top-15 / cosine ≥ 0.55 candidates, Haiku 4.5 adjudication with
  standard+strict verdicts, union-find, IdeaSpecies-compatible samples CSV), export_label_pairs.py
  (blind xlsx, ~150 pairs, key file kept closed; --evaluate gives judge precision/recall vs human and a
  cosine-only baseline), value_judge.py (two 1–5 rubric dimensions per task, English and original-text
  passes). Real runs on pilot data pending (need API).
- **Pre-registration v0.2 frozen:** `docs/preregistration.md`,
  SHA256 `b8957733ba40e7bc8534424afad4de8ec15fa1880567231d8789a50af8c1a9c4`.
  Main sampling may start; dedup/value instrument checks (§7.4, §8.3) run on pilot data + blind labels
  before any main-data result is computed.

## 2026-10-04
- Project folder connected to the assistant session; v0.2 files written directly into the folder.
  `docs/preregistration_v0.1.md` moved to `docs/archive/` (history kept; v0.2 is the frozen version).
- Environment note: API-calling steps (sampling, translation, judge calls) and the embedding-model
  download run from Alan's own terminal; the assistant's sandboxes cannot reach openrouter.ai or
  huggingface.co. `.env` is never read by the assistant.

## 2026-10-04 (pilot pipeline — real API runs)
- Translation: 240/240 ok after removing the `reasoning` parameter from judge/translator requests
  (Anthropic via OpenRouter returned HTTP 400 on `reasoning.enabled=false`; 36 items had failed before
  the fix). Fail-fast on 4xx added; failed items are retried on re-run.
- **Deviation — dedup algorithm.** Pairwise adjudication + union-find chained near-duplicates: science
  120 samples → 2 ideas (90 = all L0/L0_rep/L2, 30 = all L1), product → 9 ideas (63 PantryPilot, 48
  shared-cabinet family); 78% / 57% of candidate pairs judged "same" under the generic criterion
  (e.g., "both are randomized experiments varying AI assistance" counted as the same idea). Replaced by
  the inventory procedure (sample vs. representatives, one judge call per sample, no transitive
  chaining) with task-specific criteria. Recorded in prereg §14; prereg file hash is now
  `717c82adf7eb37a45169249ee89c149be8205191879398e942e637832ca404ac` (v0.2 + §14 only).
- The blind pair workbook (144 pairs, 9 strata) generated from the first run is kept as the human label
  set; `--evaluate` re-judges those pairs with the current criterion, so the labels score the instrument
  actually used.
- value_judge.py crashed on a response with empty content (bug in the error branch); fixed, with
  diagnostics (finish_reason, usage) recorded on failures and max_tokens raised to 300.

## 2026-10-05 (pilot pipeline complete — instrument readings, GPT-5.6 Luna, n=30/cell, pre-fix prompts)
- Dedup v2 (inventory procedure, task-specific criteria): product 120 samples → 21 ideas (strict 23);
  science → 14 (strict 18). Per-cell coverage 0.80–0.97 (standard), so n=150 should clear the 0.60
  top-up threshold comfortably. One science sample failed to parse (will be retried on re-run).
- en–en baseline behaves: D(L0_en, L0_en_rep) = 0.01 (product) and 0.13 (science); Jaccard 1.00 / 0.64.
- Pilot-only preview of the ordered factor (not evidence; single model, pre-fix prompts):
  product D(L1)=1.00, D(L2)=0.86; science D(L1)=0.97, D(L2)=0.64 — the explicit context cue moved
  the model farther than the language switch, and in science L1 collapsed to 3 ideas (two
  "Chinese cultural grounding" studies). L2_zh kept richness comparable to L0 (9 vs 9 ideas) with
  shifted probability mass (7 of 9 ideas shared with L0 but a different modal idea). If this holds in
  the main run it favours M-context over M-language (prereg §1), with "cue-induced collapse" as an
  additional pattern to report.
- Value judge (Sonnet 5.5, two 1–5 dimensions): scores compressed (mostly 3.0–3.5); share ≥ 4.0 is
  0–10% (product) and 0–27% (science) — the pre-registered threshold is applied to the *calibrated*
  score, so the gold-subset calibration (§8.3) decides whether this is judge conservatism.
  English-representation vs original-text passes: r = 0.80 / 0.82, identical in 81–88% of items;
  mean(en − orig) on Chinese-origin items = −0.07 in both tasks (translation loss small).
- Next: Alan labels the 144 blind pairs → `export_label_pairs.py --evaluate`; main sampling starts.

## 2026-10-10
- **Blind pair labels complete** (`data/processed/pilot_label_pairs.xlsx`): 144/144 pairs at both
  granularities, labelled by Alan reading the originals, without access to the key file. Human
  "same" share: 0.33 (standard), 0.30 (strict). By task × pair type (standard): product en-en 11/31,
  en-zh 9/30, zh-zh 5/36; science en-en 8/17, en-zh 9/18, zh-zh 6/12.
- Retrospective check of the *retired* v1 judge (generic criterion, pairwise): precision 0.74,
  recall 0.96 against these labels — confirms it over-merged. The current criterion is scored next
  with `export_label_pairs.py --evaluate` (re-judges the same 144 pairs).
- **Judge v2 scored against the labels** (`--evaluate`): standard precision 0.92, recall 0.71, F1 0.800
  (en–en F1 0.88, en–zh 0.91, zh–zh 0.44); strict F1 0.76; cosine-only baseline F1 0.71.
- **Deviation — judge criterion revised once (v3)**, invoked on the zh–zh subgroup failure although the
  overall F1 did not cross the 0.80 trigger (reason: the error direction inflates Chinese-cell richness,
  i.e. favours H1/H3). Causes found in the 9 zh–zh disagreements: science over-splitting on secondary
  outcomes/moderators/extra measures; product keyed on hardware rather than user-facing service
  function. v3 criteria: product = service function (pickup vs. storage vs. exchange vs. pooled buying);
  science = primary manipulation + primary outcome only; Chinese originals shown to the judge alongside
  the English rendering. Verdict caches versioned (`*_pairs_v3.jsonl`, `*_label_pairs_judged_v3.jsonl`).
  Recorded in prereg §14. Next: re-score v3 on the same 144 labels (limitation: 9 pairs informed the
  revision); no further revision allowed.
- **Judge v3 scored against the same 144 labels — FROZEN.** Standard: precision 1.00, recall 0.71,
  F1 0.83 (en–en 0.91, en–zh 0.80, zh–zh 0.71); strict F1 0.77 (zh–zh 0.53); cosine-only baseline 0.71.
  All remaining errors are misses (no false merges). Cross-language recall (0.67) sits 0.17 below en–en
  recall (0.84), slightly beyond the §7.4 tolerance of 0.15, and zh–zh recall is 0.55 — but the one
  permitted revision is spent, so v3 is frozen as is and the residual is handled by reporting, not by
  further tuning: (i) per-type recall is reported with the results; (ii) a pre-specified robustness
  analysis recomputes Chinese-cell richness after additionally merging representatives with cosine
  ≥ 0.85 (the cosine cutoff that best matched the human labels), as a lower bound on Chinese richness;
  (iii) a fresh blind label set drawn from the main data (≈100 pairs, evaluation only, no tuning) is
  recommended to replace the 144-pair estimate, nine of whose pairs informed the revision. Recall
  estimates per type rest on 11–16 positive pairs and carry wide intervals.
- Main sampling started (3,600 calls, 2 workers).
- **Main run aborted after 66 calls** (26 GPT ok; every Gemini call HTTP 400, every DeepSeek call HTTP 404).
  `api_check.py --all` with request variants: Gemini — "Reasoning is mandatory for this endpoint and
  cannot be disabled" (works without the reasoning block; served Google AI Studio; 15 reasoning tokens on
  a one-word reply); DeepSeek — "0 endpoints ... matching your ... data policy: Paid model training
  violation (account settings)" (the official host is excluded by the account's OpenRouter privacy
  setting; unpinned it would route to Modal with reasoning on by default). Qwen (Alibaba) and GPT Terra ok.
- **Decisions:** (1) per-model reasoning override added; `gemini_flash: reasoning: null` — no block sent,
  reasoning tokens logged (prereg §14 deviation); (2) Alan enables training-allowed providers in OpenRouter
  privacy settings so the pinned official DeepSeek host serves; (3) sampler now fails fast on rejected
  requests with the server's reason and trips a per-model circuit breaker after 5 consecutive rejections;
  check_runs treats reasoning tokens as expected only for models with the null override.
- `api_check.py --all` after Alan enabled training-allowed paid providers in OpenRouter privacy settings:
  all seven models ok with the exact sampling request; DeepSeek served by the official DeepSeek host with
  0 reasoning tokens; Gemini served by Google AI Studio with 16 reasoning tokens and an EMPTY reply at a
  20-token budget → `gemini_flash: max_tokens: 2500` (reasoning shares the completion budget; the
  120-word limit is enforced by the prompt). Main sampling restarted.

## 2026-10-11
- **Main sampling complete: 3,600/3,600 ok** (3 models × 2 tasks × 4 levels × 150). Served providers:
  OpenAI 1200, DeepSeek 1200, Google AI Studio 1200 (pins honoured). Output-language instruction worked:
  CJK share 0.00 in every L0/L1 cell, 0.82–0.88 in L2 cells. Reasoning tokens: GPT 0, DeepSeek 0,
  Gemini mean 922 / max 2,400 per call (mandatory reasoning, documented); Gemini science/L2_zh had 3
  truncated and 1 malformed reply (0.3% of its 1,200) — kept, flagged, handled by the pre-registered
  "exclude truncated/bad-format" robustness check, not re-sampled. Mean completion tokens (excluding
  Gemini's reasoning) 92–143 across cells; English and Chinese cells comparable.
- Analysis pipeline (`pipeline.sh main`) started: translation → dedup v3 → value judge.
- **Analysis scripts written and validated on pilot data (no main-data result computed yet).**
  `npv.py`: per cell S_obs, f1, f2, bias-corrected Chao1 N̂, coverage Ĉ, π̂ (Ĉ·x/n), M̂0, modal share,
  mean value, dispersion; value as a filter (S_V, Q̂_V = Σ z π̂, N̂_V = S_V + f̂0·φ̂_V with the
  assumption-free bounds [S_V, S_V + f̂0]); per level vs L0_en: D = 1 − Morisita–Horn, Jaccard, shared
  ideas, Spearman ρ (only with ≥ 5 shared ideas), accumulation gain (expected new ideas when the batch is
  added to L0_en, rarefaction with log-gamma), union N̂ and N̂_V; bootstrap percentile 95% CIs
  (samples resampled within cells, B = 1000 default) for every quantity and for the pre-registered
  differences (L2 − rep, L2 − L1, L1 − rep, value share and mean value L2 − L0); writes
  `results/<phase>/cells.csv`, `comparisons.csv`, `ideas_<task>.csv`, `summary.md` with the decision-rule
  tallies (≥ 5/6 for H1, ≥ 4/6 for the ordered factor). Robustness variants go to their own folder
  (`--granularity strict`, `--exclude-flagged`, `--merge-cosine 0.85`, `--value-rep orig`).
  `figures.py`: divergence by level, accumulation gain, richness and N̂_V, discovery curves, value
  landscape (fixed colour per model, blue ramp for the ordered levels). Pilot run (B = 300, ~6 s)
  reproduces the pilot observations in prereg §13: D(L1) ≈ 1.0 / 0.97, D(L2) 0.86 / 0.64, D(rep)
  0.01 / 0.13 (product / science); science L1 collapsed to 3 ideas; no sample reaches the ≥ 4.0 value
  threshold under the uncorrected judge (scores compressed around 3–3.6) — the gold-subset calibration
  is therefore load-bearing for every V result.
- `export_value_gold.py` (prereg §8.3–8.4): draws ~80 distinct ideas per task, round-robin across the
  model × level cells (an idea shown once, random sample of it, condition hidden, original text plus
  English rendering for Chinese items), blind workbook + closed key; `--evaluate` reports judge–human
  Spearman, MAE and mean difference by origin language and per dimension, fits the monotone map
  (isotonic / pool-adjacent-violators on the two-dimension mean, tied scores pooled; linear fallback when
  the isotonic fit has < 3 steps), reports the share ≥ 4.0 before/after, and writes
  `results/<phase>/value_calibration.json`, which `npv.py` applies automatically (uncorrected and
  corrected runs are reported side by side). Mechanics tested on pilot data with SIMULATED ratings; those
  artifacts were discarded, nothing simulated is kept in the project.
- `check_runs.py`: provider comparison now ignores case and punctuation ("Google AI Studio" vs
  `google-ai-studio` was a false MISMATCH). `requirements.txt`: + scipy, matplotlib.
- Procedure fixed for the main phase (order matters, both instrument checks happen before any
  hypothesis test is read): (1) `pipeline.sh main`; (2) check outputs (cell counts, translation
  coverage, inventory sizes, judge failures); (3) Alan rates `main_value_gold.xlsx` blind; (4)
  `export_value_gold.py --evaluate`; (5) `npv.py --phase main` + robustness variants; (6) optional fresh
  ≈100-pair blind label set from the main data (evaluation only); (7) replication phase (Qwen) with the
  frozen pipeline; (8) report.
- **Pipeline run on main stopped by an empty OpenRouter balance (HTTP 402 "would exceed your available
  credits").** State when interrupted: translation 3,600/3,600 ok; product dedup finished but its last
  ~45 samples were never judged (223 failed pair records); science dedup had only 228 of 1,800 samples
  judged — the remaining 1,571 "founded their own ideas", so the written science inventory (1,581 ideas)
  is void; value judge 850 samples attempted, 5 scored. Nothing of this is a property of the models.
  Actual judge cost so far: product dedup 1,755 calls ≈ $6 (Haiku 4.5, ~2,100 prompt + 270 completion
  tokens per call), science 228 calls ≈ $0.8. Remaining for main: science dedup ≈ $5.5, product top-up
  < $0.5, value judge 7,200 Sonnet calls ≈ $9.5 (≈ 550 + 20 tokens per call) — ≈ $16; replication phase
  (Qwen sampling + its pipeline) ≈ $10 more.
- **Hardening (code, no change to any measurement):** (1) `common.run_pool` — translator and value
  judge now stop after an account-level rejection (401/402/403) or 5 consecutive failures, cancelling
  queued work, instead of walking the whole phase into errors; (2) `dedup.py` stops on the same
  conditions and **never writes an inventory while any sample is unjudged** (an unjudged sample
  founding its own idea is a corrupted measurement, not a missing one); re-runs reuse every cached
  verdict; (3) the blind workbooks (`*_label_pairs.xlsx`, `*_value_gold.xlsx`) are regenerated
  automatically when they exist but carry no labels, and kept once any label is present (`--force`
  still overrides) — the main pair workbook drawn from the truncated science cache is therefore replaced
  on the re-run. Recovery = top up credits, re-run `pipeline.sh main`; the product inventory is rebuilt
  with the ~45 missing verdicts added (same seeded order, cached verdicts reused), science is judged
  from sample 229 on.
- **Judge-reply parsing made tolerant (no change to the criterion or the cache).** 30 main-run samples
  (28 product, 2 science; 1.7% of judged samples) failed with "no complete JSON in reply": the reply ends
  with finish_reason=stop but the object is invalid — an unescaped quote or raw newline inside the
  free-text `reason` field — and at temperature 0 the same reply comes back on every retry, so under the
  new "never write an inventory with an unjudged sample" rule these would have blocked the pipeline for
  ever. `dedup.parse_verdicts` now parses the JSON first and, when it is invalid, recovers the fixed-form
  verdict objects (`id`, `same_standard`, `same_strict`) by pattern; a reply missing any expected id is
  still treated as truncated and retried with the larger budget. Failed pair records now keep
  `finish_reason` and 600 characters of the raw reply for diagnosis.
- Second run of `pipeline.sh main` stopped at product sample 277 with the same HTTP 402 (balance not yet
  topped up); the new stop rule worked as intended (no inventory written, 256 cached verdicts reused).
- **Main analysis pipeline complete** (after the credit top-up): translation 3,600/3,600 (900 Chinese
  originals translated; 2 malformed Gemini science/L2 outputs flagged `format_ok=false`); dedup v3
  inventories written with every sample judged — product 300 ideas (standard) / 316 (strict) from
  1,800 samples, science 87 / 127; value judge 3,600/3,600 on both the English and the original-text
  pass (two-dimension means: product 3.26, science 3.37; share ≥ 4.0 uncorrected 8–11%); pair workbook
  regenerated from the complete verdict cache (144 pairs, 48 per language pair type).
- **Pre-registered top-up rule triggered (prereg §4, design.yaml `topup`).** After dedup,
  deepseek_flash product/L1_en_cn has coverage Ĉ = 1 − 62/150 = 0.587 < 0.60 (every other cell of
  both tasks ≥ 0.75). Rule: every cell of that task → n = 250. Applied as `topup.applied: {main: [product]}`;
  `sample.py` now derives n per task from it, so the existing 1,800 product samples stay untouched and
  reps 150–249 (1,200 new calls, interleaved across the 12 product cells) are added under the identical
  frozen condition; science is unchanged. The top-up batch is sampled later than the first 150 — the same
  for every product cell, so the level comparison is not confounded; the rep index is kept in every
  record for a first-150-vs-top-up robustness check. The product inventory is rebuilt from the 3,000
  samples (same seeded visiting rule, cached verdicts reused); the science inventory re-run is identical.
  Gold value ratings are drawn and rated in parallel (calibration is per task and per sample, independent
  of the inventory partition).

## 2026-10-12
- **Top-up complete and main pipeline re-run to completion.** Product: 3,000 samples (250 per cell;
  pins honoured, 0 failures); translation 4,800/4,800; product inventory rebuilt from all 3,000 samples
  — 426 ideas (standard) / 457 (strict); every product cell now has Ĉ ≥ 0.62 (deepseek_flash
  L1_en_cn: f1 = 95 of 250, Ĉ = 0.62), so the pre-registered rule is satisfied and no further top-up
  applies; science unchanged (87 / 127, identical re-run from cache). Value judge 4,800/4,800 on both
  passes. The product inventory rebuild needed ≈ 2,700 new judge calls (≈ $9.5), not the few dozen
  estimated: the enlarged sample set changes the seeded visiting order, so most samples met different
  representatives. Two further interruptions, both handled by the stop rule with nothing written: a
  second HTTP 402 (balance) and an HTTP 403 "Key limit exceeded (monthly limit)" — the API key's own
  monthly spending cap, raised by Alan in the key's settings.
- Pair workbook regenerated from the final verdict cache (144 pairs; unlabelled). Gold value workbook to be
  regenerated from the final inventory before rating (the earlier one, drawn from the 1,800-sample product
  inventory, was never rated).
- **Gold value ratings done (Alan, blind): 144 ideas (product 78, science 66), drawn from the final
  inventory, every row rated.** Judge–human agreement (English-representation pass, two-dimension mean):
  product ρ = 0.49, MAE 0.40, judge − human = −0.19; science ρ = 0.66, MAE 0.45, judge − human = −0.43
  (the gap sits almost entirely in *impact*, −0.79; feasibility −0.08). The bias is the same for
  English- and Chinese-origin ideas (product −0.20 vs −0.17; science −0.45 vs −0.38), i.e., the judge
  is stricter than the analyst but not differentially by language — the property the cross-language
  comparison needs. Original-text judge pass agrees to the same degree (ρ 0.50 / 0.64).
- **Calibration outcome and how V is reported (decided before any hypothesis test was computed).**
  The pre-registered isotonic map (§8.3) is a conditional mean E[human | judge]; with ρ ≈ 0.5–0.66 it
  shrinks toward the centre and its top step is 3.75 (product) / 4.25 (science), so the pre-registered
  rule z = 1[calibrated ≥ 4.0] yields 0% valuable ideas in product and ≈ 9% in science, while the analyst
  rated 27% / 52% of the same gold ideas ≥ 4.0. This is a known property of threshold-after-conditional-
  mean calibration, not a feature of the ideas. Reporting: (1) primary = pre-registered isotonic
  calibration, with this consequence stated; (2) uncorrected judge side by side, as pre-registered;
  (3) **exploratory, added now:** z_i = P(human ≥ 4.0 | judge score), a monotone (PAV) map fitted on the
  same gold subset, used as an expected valuable indicator in S_V, Q̂_V, φ̂_V and N̂_V (`npv.py
  --value-mode prob`); it reproduces the gold-subset shares by construction (0.27 / 0.52). The N and P
  results do not depend on any of this. Figures for V use (3) with (1)–(2) in the tables.
- **Main-phase N–P–V analysis computed** (`npv.py --phase main`, B = 1000, seed 20260930) plus the
  pre-specified robustness variants (strict granularity; flagged samples excluded; zh→en absorption at
  cosine ≥ 0.85; original-text value pass) and the two value-reporting variants (uncorrected judge;
  exploratory P(valuable | judge)). Decision-rule tallies: H1 6/6, ordered factor reversed 6/6 (L1
  farther from L0 than L2 in every combination), L1 vs baseline 6/6, H3 3/6 (gain) / 1/6 (union N̂), H4
  0/6 under the pre-registered calibration and 1/6 under P(valuable | judge), C2 mean value L2 < L0 in 6/6.
  The same tallies hold in every robustness variant (H3 drops to 1/6 under zh→en absorption).
- **Two analysis-code decisions made after the first run, both documented as deviations from the v0.2
  wording and both leaving every tally unchanged:** (1) the `--merge-cosine` robustness check is
  implemented as one-directional absorption of each Chinese-origin idea into its nearest English-origin
  idea (no transitive chaining; chaining at 0.85 collapses the single-topic science task to one idea,
  which is not a lower bound on Chinese richness but a different inventory); (2) intervals: the
  replicate distribution of overlap/richness statistics is systematically offset from the point estimate
  by the resampling mechanics (naive resampling duplicates samples and drops ≈ 37% of singletons, which
  inflates D and deflates richness; the Chao et al. assemblage bootstrap, now the default, restores
  richness but treats unseen ideas as cell-specific), so intervals are reported as percentile intervals
  recentred on the point estimate (spread from the bootstrap, offset removed). The pre-registered naive
  percentile intervals are kept as `results/main_naiveboot_pctl/`; they give identical tallies.
- **Semantic breadth, idea table, cross-checks.** `npv.py` now also reports, per level vs L0_en, the
  between-region distance (mean cosine distance between the two cells' idea representatives), its ratio to
  the cell's within-region dispersion, and the shift of the π̂-weighted centroid; the idea-level table
  carries origin share, producing models/levels and the nearest other idea; `fig5` maps each task's pooled
  idea space (2-D PCA of representatives) with circle area ∝ π̂ and fill = value. `--max-rep 149`
  (first 150 product samples only) reproduces every product D within the full-sample intervals — the
  top-up batch is exchangeable with the first batch. The reference toolkit (IdeaSpecies, 22 tests pass)
  run on the same inventories (`results/main/toolkit_runs/`, `toolkit_input_<task>.csv`) returns identical
  S_obs, f1, f2, N̂, Ĉ, S_V, N̂_V and Q̂_V for all 24 cells (max |Δ| < 0.001).
- **Pre-registered back-translation controls (C1(b), §8.3) scheduled now** — `scripts/backtranslation.py`:
  100 L0_en originals (50 per task over the three models) en→zh→en with the pipeline's translator; the
  false-split floor = share of originals that the identical instruments (cosine filter + judge v3) fail to
  re-identify as their own back-translation; the value judge's back-translation − original difference
  bounds translation-induced value loss; `--report` converts the floor into the D it can produce by
  splitting that share of the L0_en_rep cell. Offline-tested with canned replies; to be run by Alan
  together with the replication phase.

## 2026-10-13
- **Replication phase complete (Qwen3.7-Plus, Alibaba host pinned, 1,200/1,200 ok, 0 reasoning tokens),
  run through the frozen pipeline** (prompts, translator, dedup judge criteria v3, value judge, calibration map
  copied from the main gold subset). Coverage ≥ 0.81 in every cell — top-up rule not triggered. Every
  directional result replicates: H1 2/2 (D(L2) − D(rep) = 0.65 / 0.47), ordering reversed 2/2 (D(L1) ≈ 1.00;
  D(L2) − D(L1) = −0.22 / −0.47), L1 relocates (centroid shift 0.45 / 0.27) while L2 reweights (0.19 / 0.01),
  China-reference check L1 1.00 / L2 ≤ 0.01, H3 0/2, H4 0/2. Value: science L2 < L0 (−0.12) as in every
  model; product L2 > L0 (+0.34; valuable share +0.07 [0.05, 0.10]) — the one combination of eight in which
  the Chinese prompt raises value. Recorded as the model-origin moderator on the value effect (C2 split
  verdict), not as a change to any main-phase conclusion. All robustness variants unchanged
  (`results/replication_*/`). `scripts/fig_combined.py` draws the four-model figure (`results/combined/`).
- Report updated (`docs/report.pdf`): §5.9 replication, §5.6 C2, summary and
  interpretation adjusted accordingly. Remaining: back-translation control (§5.7c).
- **Back-translation control run (pre-registered C1(b), §8.3): 100/100 ok.** Cosine original vs
  back-translation median 0.987 (min 0.907 / 0.919), none below the 0.55 cutoff; dedup judge v3 re-identified
  100 of 100 at both granularities; value judge difference −0.02 [−0.08, +0.04] / −0.02 [−0.07, +0.03].
  False-split floor = 0.000; the divergence it can produce equals the observed null baseline. H1 is therefore
  claimed as pre-registered. Report §5.7(c), summary, robustness table and limitations updated; report final.

## 2026-11-28
- **Public-release preparation (no measurement, result or document content changed).** Repository named
  `llm-idea-space`; the report is `docs/report.pdf` (editable copy `docs/report.docx`) with the author line
  changed to the analyst's name; the internal project-stage naming was removed from file names, code comments,
  the OpenRouter app title and the README, and the README was rewritten for readers outside the project; the
  context line of `docs/preregistration.md` was reworded (see its version-history line). Large intermediate
  files (`*_ideas.jsonl`, `*_pairs_v3.jsonl`, `*_emb.npy`, `main_values_*.jsonl`) are distributed as the
  release asset `llm-idea-space-data-v1.0.zip` rather than tracked in git; absolute paths in the
  reference-toolkit logs were replaced by repository-relative paths.
