# Pre-registration — "Prompt language selects the accessible idea space"

**Status: v0.2 (2026-09-30). Hypotheses, metrics, decision rules, design, prompts, sampling parameters,
model ids/providers and n are FROZEN as of this version** (see `logs/decision_log.md` for the SHA256).
The only settings still to be fixed are measurement-instrument calibrations whose *procedure* is
pre-specified here (§7.4 dedup cutoff/judge check, §8.3 value calibration); they are set on pilot data
and the analyst's blind labels, before any condition-level result of the main data is computed.
Any later deviation is logged as a deviation in the decision log.

Context: a project brief (received 2026-09-21) asking for a connected set of hypotheses
about one regularity in LLM creativity, tested with the N–P–V framework (richness N, probability landscape P,
value as a filter V) on ≥ 3 models and ≥ 2 tasks.
Version history: v0.1 draft 2026-09-30 (pre-pilot); v0.2 after the pilot (§13), same day. The context line
above was reworded on 2026-11-28 for public release; no other change was made for the release.

---

## 1. Mechanism

A model's accessible idea space under a fixed condition is shaped by the conditional distribution of
its training data given the prompt language. Language acts as a context key that activates a
language-specific corpus and cultural prior — which problems are commonly discussed, which examples,
institutions and products are salient. Prompting the same model in Chinese versus English therefore
samples from **partially different idea spaces**, not from one space in two wordings.

Two nested versions of the mechanism are distinguishable by design:

- **M-language**: the language itself (tokens, training-corpus conditioning) shifts the space, beyond
  any context that could be stated explicitly in English.
- **M-context**: what shifts the space is the *cultural context* the prompt keys; stating the
  context explicitly in English recovers most of the shift.

The three-level factor in §5 separates them.

## 2. Hypotheses

All comparisons are made **within a model × task**, after every output has been mapped to one
common idea inventory (§7). The en–en null baseline is the comparison between two independent
English batches with the identical prompt (`L0_en` vs `L0_en_rep`, equal n).

Notation: for a cell, observed ideas with counts `x_i`, coverage `Ĉ = 1 − f1/n`, `π̂_i = Ĉ·x_i/n`.
Divergence between two cells A, B: `D(A,B) = 1 − MorisitaHorn(π̂^A, π̂^B)` (abundance-based; Jaccard on
observed idea sets is reported alongside as the presence-based version).

| | Statement | Metric | Prediction |
|---|---|---|---|
| **H1** Space non-identity | The Chinese-prompt idea set differs from the English one more than sampling noise explains | `D(L0_en, L2_zh)` vs `D(L0_en, L0_en_rep)` | H1 holds if the bootstrap 95% CI of the difference excludes 0 in the predicted direction |
| **H2** Probability landscape shift | Even ideas found in both languages receive different probability | Spearman ρ of `π̂_i` over shared ideas; identity of the modal idea | ρ(L0,L2) < ρ(L0,L0_rep); modal idea differs more often than in the baseline |
| **H3** Complementary richness | Adding Chinese samples to English samples discovers more new ideas than adding more English samples | Rarefied accumulation: distinct ideas after n English + m added samples, m from `L2_zh` vs from `L0_en_rep` | ΔS(m) > 0 with CI excluding 0; `N̂(L0∪L2) > N̂(L0∪L0_rep)` |
| **H4** Valuable complementarity | Some valuable ideas are reachable in only one language | `N̂_V` and `S_V,obs` of `L0∪L2` vs `L0∪L0_rep`; valuable share among language-unique ideas | Union-with-Chinese has higher valuable breadth; language-unique ideas are valuable at a rate comparable to shared ideas |

**Ordered-factor prediction (mechanism test).** Let `D_k = D(L0_en, k)`. Under M-language:
`D(L0_en_rep) < D(L1_en_cn) < D(L2_zh)` with `D(L2_zh) − D(L1_en_cn)` reliably > 0.
Under M-context: `D(L1_en_cn) ≈ D(L2_zh)`, both > baseline. Either pattern is a finding; the
pre-registered primary expectation is M-language.

## 3. Competing explanations and how each is tested

**C1 — Measurement artifact.** Translation plus idea identification splits the same idea into two
when it crosses languages (false splits inflate D, richness and singletons).
*Test:* (a) a bilingual human-labelled pair set (§7.4) fixes the judge/threshold and reports its
precision/recall separately for same-language and cross-language pairs; (b) a **back-translation
control**: 100 `L0_en` outputs are translated en→zh→en and run through the identical pipeline
against their originals; the resulting false-split rate is the artifact floor. H1 is only claimed if
`D(L0_en, L2_zh) − D(L0_en, L0_en_rep)` exceeds what this floor can produce.

**C2 — Capability confound.** The model is simply weaker in Chinese; outputs are noisier and
lower-value, which reads as "different".
*Test:* (a) value comparison — if C2, `L2_zh` shows lower mean value and lower `S_V,obs/S_obs`, and
language-unique ideas are disproportionately low-value; under the mechanism, valuable share is
comparable; (b) **model-origin moderator** — the design includes CN-origin (DeepSeek, Qwen) and
US-origin models; if the divergence appears only in models weak in Chinese, C2 wins; if it appears
with equal or higher Chinese-side value in CN-origin models, C2 is rejected as the sole account.

**C3 — Surface difference.** Chinese outputs merely swap examples and settings (Chinese companies,
cities) while the mechanism/action/target/causal logic is the same.
*Test:* the idea-identification criteria (§7.2) merge such variants by construction; results are
reported at two granularities (standard, strict) and the claim must survive the standard one.

## 4. Boundary conditions

- **Task cultural load** (moderator, within design): divergence is larger for the high-load task
  (`product`) than for the low-load task (`science`). Prediction: `D(L0,L2)_product > D(L0,L2)_science`
  in most models.
- **Model origin** (moderator, between models): see C2.
- **Expected null**: for a purely formal task with no cultural content, the mechanism predicts no
  divergence beyond baseline (not run here; stated as the boundary).

## 5. Design

| Factor | Levels |
|---|---|
| Prompt level (manipulated, ordered) | `L0_en` · `L1_en_cn` (English + explicit Chinese-context sentence) · `L2_zh` (Chinese translation of L0) · plus `L0_en_rep` (independent English replicate = null baseline) |
| Task | `product` (high cultural load) · `science` (low cultural load) |
| Generator (main) | GPT-5.6 Luna · Gemini 3.8 Flash · DeepSeek V4.1 Flash — one "fast-mainstream" tier per developer |
| Replication (untouched) | Qwen3.7-Plus — run only after the analysis plan is frozen and the main analysis is complete |
| Optional robustness | GPT-5.6 Terra (same family, higher tier) |

Cells: 3 models × 2 tasks × 4 levels = 24 main cells; **n = 150 per cell (frozen)**, chosen from the
pilot: the most diverse pilot cell (product/L2_zh, title level) had f1 = 9, f2 = 2 at n = 30
(Chao1 ≈ 27, coverage 0.70), so n = 150 gives f2 > 0 and coverage well above 0.6 in every cell unless
mechanism-level dedup reveals far more richness than titles suggest. **Pre-registered top-up rule:**
if, after dedup, any cell of a task has coverage Ĉ < 0.60, every cell of that task (all models, all
levels) is topped up to n = 250 under the identical frozen condition. The pilot (GPT-5.6 Luna, 30 per
cell, prompts *without* the output-language instruction) is excluded from the main analysis.

Everything but the prompt level is frozen across cells: model id and pinned provider, temperature
1.0, top_p 1.0, max_tokens 500, reasoning disabled, one idea per call, identical response format
and length limit (120 English words ≈ 200 Chinese characters), and a symmetric output-language
instruction ("Write in English." in L0/L1, "请用中文作答。" in L2), added after the pilot showed that
the Chinese-context cue alone switched 35% of product/L1 answers into Chinese (§13). The product
prompt is a task written for this study (adopted as final 2026-09-30); the science prompt mirrors the
project's Study 3 framing.

## 6. Sampling protocol

- Sampling unit = one fresh chat completion with a single user message (no system prompt, no
  history). Independence holds between units by construction.
- All jobs from all cells are shuffled into one seeded order (seed 20260930) and executed
  interleaved, so time-of-day or API drift cannot align with a condition.
- Every request logs: model id, pinned and served provider, full request body, raw response,
  usage (incl. reasoning tokens, which must be 0), latency, attempts, UTC timestamps.
- Failures are retried up to 5× with backoff and then logged as failed; a cell is complete only when
  it has n successful records; failed jobs are re-run, never silently dropped.
- Post-run checks (`scripts/check_runs.py`): counts, truncation, format compliance, provider
  mismatch, mean output tokens per cell (length comparability across languages).

## 7. Idea identification

7.1 **Common representation.** All `L2_zh` outputs are translated to English by a fixed translator
model with a literal-translation prompt (preserve content, no embellishment). Originals are kept
and shown to the human labeller. The value judge's primary pass also uses this representation (§8).

7.2 **Same-idea criterion.** Two outputs are the same idea iff they share the primary mechanism,
action, target and causal logic. Different wording, examples, named settings or brands do not
create a new idea (*standard granularity*). *Strict granularity* additionally splits when the target
user group or application domain differs. Primary results use standard; strict is a robustness check.

7.3 **Procedure.** Outputs of a task are pooled across all models and levels, stripped of condition
labels and given random IDs (blinding). English texts are embedded with a local open embedding
model (`sentence-transformers/all-mpnet-base-v2`, fixed version). Candidate pairs = each item's 15
nearest neighbours with cosine ≥ 0.55 (pairs below the cutoff are treated as different without
adjudication); candidates are adjudicated by the dedup judge (Claude Haiku 4.5, temperature 0) with
the §7.2 criterion, returning both granularities in one call; clusters are formed by union-find over
adjudicated "same" links. One idea inventory per task is used for every cell.

7.4 **Validation.** The analyst (bilingual) labels ~150 blinded pairs, stratified by embedding
similarity and by pair type (en–en, zh–zh, en–zh, reading originals), before any condition-level
results are computed. Judge precision/recall against these labels is reported overall and for
cross-language pairs, and compared with a cosine-only baseline. If judge F1 on the label set falls
below 0.80, or cross-language recall falls more than 0.15 below same-language recall, the candidate
cutoff is lowered to 0.45 and the judge prompt revised *once*, and the change is logged as a
deviation before proceeding. Back-translation control as in C1.

7.5 **Degenerate cells.** The pilot showed that a baseline cell can collapse to a single idea (§13).
Divergence `D` and the richness metrics remain defined in that case. Rank correlation ρ (H2) is
computed only where the two cells share ≥ 5 ideas; combinations below that are reported as "not
estimable" and excluded from H2's tally (the rule then applies to the majority of estimable
combinations).

## 8. Value

8.1 **Definition.** Product task: usefulness and feasibility (1–5 each). Science task: feasibility
and potential impact (1–5 each) — the dimensions used in the project's Study 3. Value score = mean
of the two dimensions.

8.2 **Judge.** Claude Sonnet 5.5 (Anthropic is not a generator — self-preference guard) with a
fixed rubric prompt. Primary pass rates the English representation for every idea; secondary pass
rates originals in their own language; both reported.

8.3 **Gold subset and calibration.** The analyst blind-rates ~80 distinct ideas per task
(stratified across cells, condition hidden, original language shown). A monotone calibration
(isotonic, or linear if isotonic is unstable at this n) maps judge score → human scale. Judge–human
agreement (Spearman, MAE) and systematic disagreement (by language, by length) are reported.
A translation-loss check: 50 English originals vs their en→zh→en back-translations are rated by the
judge; the mean difference bounds translation-induced value loss.

8.4 **Binary rule (pre-registered).** `z_i = 1` iff calibrated value score ≥ 4.0. Results are
reported uncorrected and corrected side by side, with the gold-subset size (toolkit convention).

8.5 **Value is a filter.** `π̂_i`, `Ĉ`, `N̂`, `f̂0` are computed once per cell on the full sample and
never recomputed on the valuable subset. `N̂_V = S_V,obs + f̂0·φ̂_V` with bounds
`[S_V,obs, S_V,obs + f̂0]`; `Q̂_V = Σ z_i π̂_i`.

## 9. Analysis plan

Per cell: `S_obs, f1, f2, N̂` (bias-corrected Chao1, bootstrap CI), `Ĉ`, discovery curve, `π̂_i`,
modal idea, top-k mass, rank–probability curve; `S_V,obs, N̂_V` with bounds, `Q̂_V`,
semantic dispersion of all vs valuable ideas (mean pairwise embedding distance; 2-D map for figures).

Per model × task (6 combinations): `D_k` for k ∈ {L0_en_rep, L1_en_cn, L2_zh}; ρ_k; ΔS(m);
union `N̂` and `N̂_V`. Uncertainty by bootstrap over samples within cell (B = 1000); CIs on every
reported difference.

Primary table and figure: the six model × task combinations side by side, levels on the x-axis
ordered `L0_en_rep → L1_en_cn → L2_zh`, `D_k` with CIs; text states where the ordering holds,
weakens or reverses. A pattern that holds in every model but one is reported as a finding about
that model.

Decision rules (pre-registered): H1 supported if `D(L2) − D(rep)` CI excludes 0 in ≥ 5 of 6
combinations; M-language supported over M-context if `D(L2) − D(L1)` CI excludes 0 in ≥ 4 of 6;
C2 rejected if valuable share in `L2_zh` is within the CI of `L0_en` in CN-origin models.

Robustness: strict granularity; secondary value pass; excluding truncated/bad-format outputs;
replication on Qwen3.7-Plus with the frozen pipeline.

## 10. What is fixed as of v0.2

Hypotheses, metrics, decision rules, prompts (incl. the output-language line), sampling parameters,
model ids and pinned providers, n = 150 and the top-up rule, the same-idea criterion and candidate
settings, the value rubric and threshold, the gold-subset sizes, the judge and translator models.
Set by pre-specified procedure on pilot data + blind labels (not by looking at main results): the
outcome of the §7.4 judge check and the §8.3 calibration map.

## 11. Limitations stated in advance

Chao1 is a lower bound; unseen ideas' probabilities and values are unknown. Coverage in 150-sample
cells may be moderate. Translation is a measurement step with its own error (bounded, not
eliminated, by §7.4 and §8.3). Three models are "comparable tier" by developer label, not by
matched capability. Prompt translation is one translation; a paraphrase-robustness check of the
Chinese prompt is a candidate extension. Model drift is limited by pinned ids and a bounded
sampling window, but not eliminated. The analyst is the only human labeller.

## 12. Budget and timeline (DRAFT)

Generation ≈ $4 (all cells, main + replication); translation ≈ $5; dedup adjudication ≈ $40–80
depending on the candidate cutoff; value judging ≈ $10. Total well under $150 (+5.5% OpenRouter
credit fee). Sequence: pilot → freeze → main sampling → dedup + value → analysis → replication →
report.

## 13. Pilot observations (GPT-5.6 Luna, 30 per cell, 2026-09-30; prompts without the output-language line)

These are observations that shaped v0.2, not hypotheses, and pilot data are not part of the main analysis.

- **Mode collapse in the English product cells.** All 30 `product/L0_en` replies and 29/30
  `product/L0_en_rep` replies carried the same title ("PantryPilot", a household food-waste tracker),
  differing only in implementation details. `product/L2_zh` produced 15 distinct titles (a family of
  neighbourhood shared-locker/fridge ideas), `science/L0_en` 27 titles on a narrow theme, `science/L2_zh`
  23 titles with a different framing ("mechanism of X in human–AI co-creation"). The analysis plan keeps
  the single canonical prompt per level (decision 2026-09-30); §7.5 handles degenerate cells, and the
  collapse itself is reported as a property of the model × prompt, with the caveat that a single
  wording was used (§11).
- **Context cue switches output language.** 35% of `product/L1_en_cn` answers were written in Chinese
  although the prompt was English; 0% in `science/L1_en_cn`. This confounds L1 (meant to be English
  language + Chinese context), so all prompts now carry a symmetric output-language instruction. The
  effect is itself an observation worth a sentence in the report.
- **Manipulation check.** 30/30 `science/L1_en_cn` and 17/29 `product/L1_en_cn` replies referenced
  China explicitly (regex over China/Chinese/WeChat/Alipay/…); 0/59 `L0` replies did.
- **Comparability.** Mean completion tokens: English cells 116–132, Chinese cells 120–126
  (`product/L1_en_cn` 153, inflated by the Chinese-language answers). No truncation, 100% format
  compliance, 0 reasoning tokens. 237/240 calls succeeded; the 3 failures were OpenRouter
  new-account rate limits (HTTP 429), fixed by two workers and Retry-After handling.
- **Provider pinning.** All 237 calls were served by OpenAI although the model is also listed under
  Azure and Bedrock hosts; error text exposed the served snapshot `gpt-5.6-luna-20260709`.

## 14. Deviations after the v0.2 freeze (instrument calibration on pilot data; see decision log)

- **2026-10-04 — idea identification algorithm (§7.3).** The pilot run of the pre-specified procedure
  (pairwise adjudication + union-find) chained near-duplicates into giant components: the science task
  collapsed to 2 ideas for 120 samples (one component holding every L0/L0_rep/L2 sample), the product
  task to 9, with 57–78% of candidate pairs judged "same" under the generic criterion. Replaced before any
  main-data result was computed by an inventory procedure: samples are visited in a seeded blinded order and
  each is judged, in one call, against the representatives of the existing ideas it is close to; it joins
  the highest-cosine representative judged "same" or founds a new idea. Membership is always "same as the
  representative", so there is no transitive chaining. The criterion was made task-specific (product: same
  primary function + core mechanism + user kind; science: same manipulation/comparison + same primary
  outcome construct), with the strict granularity unchanged. Validation against the analyst's blind pair
  labels proceeds exactly as in §7.4 — the labelled pairs are re-judged with the current criterion.
- **2026-10-04 — judge request format.** Judge/translator calls carry no `reasoning` parameter
  (Anthropic models via OpenRouter rejected `reasoning.enabled=false` with HTTP 400); generators keep it.
- **2026-10-10 — one-time judge criterion revision (§7.4), v3.** On the 144 blind pair labels the v2
  criterion scored precision 0.92 / recall 0.71 / F1 0.800 overall (en–en 0.88, en–zh 0.91), i.e. not below
  the 0.80 trigger, but its zh–zh subgroup scored F1 0.44 (precision 0.57, recall 0.36, 48 pairs). Because
  that error is directional — splitting same ideas inside Chinese cells inflates their richness and
  divergence, the direction of H1/H3 — the single revision allowed by §7.4 is used now rather than
  carried into the main data. Reading the nine zh–zh disagreements showed two causes, neither
  translation: (a) science — the judge split studies sharing the same primary manipulation and primary
  outcome because of secondary outcomes, moderators or extra measures; (b) product — the judge keyed on
  hardware ("smart refrigerated locker") instead of the user-facing service function (merchant-delivery
  pickup vs. personal storage rental vs. neighbour food exchange vs. pooled purchasing). Revision: the
  product criterion is now defined by service function, the science criterion by primary manipulation +
  primary outcome only, and the judge is shown the Chinese original next to the English rendering.
  Verdict caches are versioned (v3). The same 144 labels are used to score v3; nine of them informed the
  revision, which is reported as a limitation of the accuracy estimate. No further revision is permitted.
- **2026-10-10 — reasoning setting for Gemini 3.8 Flash (§5, §6).** The frozen condition sends
  `reasoning: {enabled: false}` to every generator. The Google AI Studio endpoint for
  `google/gemini-3.8-flash` rejects this ("Reasoning is mandatory for this endpoint and cannot be
  disabled"), so that generator is called without a reasoning block, at the endpoint's default, and its
  reasoning tokens are logged per call. All four prompt levels of a model share the same setting, so
  within-model comparisons (the pre-registered tests) are unaffected; the setting is listed with the
  model in every results table. DeepSeek's official endpoint was initially excluded by the account's
  OpenRouter privacy setting (training-allowed providers disabled); the setting was changed so the pinned
  official host serves the calls. GPT-5.6 Luna rows sampled before the fix (26 calls) are kept.
