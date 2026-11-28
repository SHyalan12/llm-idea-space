#!/usr/bin/env python3
"""Step 2: identify distinct ideas per task (pooled across all models and levels, blinded).

Algorithm (v2, 2026-10-04 — replaces pairwise union-find, which chained near-duplicates into giant
clusters in the pilot):
  1. embed every sample's English idea text with a local sentence-transformers model (fixed version);
  2. visit the samples in one seeded random order (condition labels hidden from the judge);
  3. for each sample, take the inventory ideas whose representative text has cosine >= candidate_cosine_min
     (top-k by cosine) and ask the dedup judge, in ONE call, which of those representatives — if any — is
     the same idea, at both granularities (task-specific criterion in JUDGE_PROMPT);
  4. assign the sample to the highest-cosine representative judged "same"; otherwise it founds a new
     inventory idea and becomes its representative. Membership is therefore always "same as the
     representative" — no transitive chaining.
  Standard and strict inventories are built in parallel from the same judge calls; every
  (sample, representative) verdict is cached in data/processed/<phase>_<task>_pairs_<CRITERIA_VERSION>.jsonl.
  Criteria v3 (2026-10-10): product judged by user-facing service function, science by primary manipulation +
  primary outcome only; Chinese originals shown alongside English renderings (see prereg §14).

Outputs (per task):
  <phase>_<task>_members.csv            sample_id, cell columns, idea_standard, idea_strict
  <phase>_<task>_ideas_<gran>.csv       idea_id, size, canonical_title, n per cell
  <phase>_<task>_samples_<gran>.csv     one row per sample: model_key, level, idea (IdeaSpecies 'samples' format)

  python scripts/dedup.py --phase pilot --task product [--mock-embed] [--mock-judge]
"""
import argparse, re, csv, hashlib, json, random, sys
from collections import defaultdict, Counter
import numpy as np
from common import (ROOT, PROCESSED, load_design, load_models, api_key, now, read_jsonl, append_jsonl,
                    chat_with_retry, judge_body, extract_json, message_content, account_error)

CRITERIA_VERSION = "v3"   # bump when CRITERIA or JUDGE_PROMPT change: verdict caches are keyed by this

CRITERIA = {
    "product": """Judge the SERVICE FUNCTION from the user's point of view — what a user actually does with the product (for
example: receive a merchant's delivery from a locker; rent storage space for their own things; exchange or give away
food with neighbours; pool purchases with neighbours; track what is in their own pantry). Two proposals are the SAME
idea when they offer the same primary function, through the same core mechanism, to the same kind of user.
Hardware details (a smart cabinet, sensors, number of temperature zones, QR codes), payment model, which extra product
categories are allowed, partners, named cities or brands, level of detail, or wording do NOT make a new idea.
A different primary user function DOES make a new idea, even when the hardware looks identical: a pickup locker that
merchants fill and residents collect from is a different idea from a locker residents rent to store their own food,
and both differ from a cabinet where neighbours share or trade food with each other. Likewise a smart scale that
tracks pantry stock and a neighbourhood shared fridge are different ideas.""",
    "science": """Two proposals are the SAME idea when they pose the same research question: the same PRIMARY manipulated factor or
comparison AND the same PRIMARY outcome construct, tested through essentially the same study logic. The following
do NOT make a new idea: secondary outcomes, moderators or individual-difference variables, extra measurements
(EEG, eye tracking, process logs, follow-up periods), the number of levels of the manipulation, "boundary" or
"optimal level" framings of the same manipulation, participant population, sample size, named instruments, country,
or wording. A different primary manipulation (e.g., AI generating ideas vs. AI critiquing the human's ideas vs. AI
feedback timing) or a different primary outcome (e.g., originality vs. perceived ownership vs. cultural authenticity)
DOES make a new idea — even if both are randomized experiments about AI and creativity.""",
}

JUDGE_PROMPT = """You are maintaining an inventory of DISTINCT IDEAS proposed for the same task. Decide whether the NEW
proposal is the same idea as any of the EXISTING inventory ideas listed below.

Criterion for "same idea" (standard):
{criterion}

Strict granularity: additionally treat the proposals as DIFFERENT if the target user group / participant population
or the application domain differs, even when the core mechanism or research question is the same.

NEW proposal:
<<<
{new}
>>>

EXISTING ideas (each shown in English; where a proposal was written in Chinese, its original text follows its English
rendering — use both):
{existing}

For EVERY existing idea, answer at both granularities. Reply with ONE compact JSON object on a single line, nothing
before or after it, exactly:
{{"verdicts": [{{"id": 1, "same_standard": true|false, "same_strict": true|false}}, ...], "reason": "<one sentence>"}}"""


VERDICT_OBJ = re.compile(r"\{[^{}]*\}")
VERDICT_KEY = {k: re.compile(rf'"{k}"\s*:\s*(\d+|true|false)', re.I) for k in ("id", "same_standard", "same_strict")}


def parse_verdicts(content, n_expected):
    """{id: (same_standard, same_strict)} and the reason from a judge reply.
    The JSON object is parsed first; when it is invalid — in practice an unescaped quote or a raw newline inside the
    free-text "reason" (28 product + 2 science samples on the main run, deterministic at temperature 0, so a plain
    retry never recovers) — the fixed-form verdict objects are recovered by pattern instead. Returns (None, reason)
    when any expected id is missing (truncated reply), so the caller can retry with a larger budget."""
    reason = ""
    try:
        js = extract_json(content)
        verd = {int(v["id"]): (bool(v["same_standard"]), bool(v["same_strict"])) for v in js["verdicts"]}
        reason = str(js.get("reason", ""))[:300]
    except Exception:                                # noqa: BLE001
        verd = {}
        for obj in VERDICT_OBJ.findall(content):
            got = {k: rx.search(obj) for k, rx in VERDICT_KEY.items()}
            if all(got.values()):
                verd[int(got["id"].group(1))] = (got["same_standard"].group(1).lower() == "true",
                                                 got["same_strict"].group(1).lower() == "true")
        m = re.search(r'"reason"\s*:\s*"(.{0,300})', content, re.S)
        reason = ((m.group(1) if m else "").split('"}')[0].replace("\n", " ")[:280] + " [recovered by pattern]")
    if any(j not in verd for j in range(1, n_expected + 1)):
        return None, reason
    return verd, reason


def embed(texts, model_name, mock):
    if mock:
        vecs = []
        for t in texts:
            rng = np.random.default_rng(int(hashlib.md5(t.lower()[:60].encode()).hexdigest()[:8], 16))
            vecs.append(rng.standard_normal(64))
        v = np.array(vecs); return v / np.linalg.norm(v, axis=1, keepdims=True)
    from sentence_transformers import SentenceTransformer
    m = SentenceTransformer(model_name)
    return np.asarray(m.encode(texts, normalize_embeddings=True, batch_size=32, show_progress_bar=False))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--phase", required=True)
    ap.add_argument("--task", required=True)
    ap.add_argument("--mock-embed", action="store_true")
    ap.add_argument("--mock-judge", action="store_true")
    ap.add_argument("--max-candidates", type=int, default=8, help="representatives shown to the judge per sample")
    args = ap.parse_args()

    design = load_design(); dd = design["dedup"]; models = load_models(); jcfg = models["dedup_judge"]
    ideas = [r for r in read_jsonl(PROCESSED / f"{args.phase}_ideas.jsonl")
             if r.get("status") == "ok" and r["task"] == args.task]
    if not ideas:
        sys.exit("no processed ideas — run translate.py first")
    ideas.sort(key=lambda r: r["sample_id"])
    random.Random(design["shuffle_seed"]).shuffle(ideas)            # blinded, seeded visiting order
    texts = [r["idea_text_en"] for r in ideas]; sid = [r["sample_id"] for r in ideas]
    shown = [t if r["lang_orig"] != "zh" else f"{t}\n--- original (Chinese) ---\n{r['text_orig']}" for t, r in zip(texts, ideas)]
    n = len(ideas)
    print(f"{args.phase}/{args.task}: {n} samples")

    E = embed(texts, dd["embedding_model"], args.mock_embed)
    np.save(PROCESSED / f"{args.phase}_{args.task}_emb.npy", E)

    pairs_path = PROCESSED / f"{args.phase}_{args.task}_pairs_{CRITERIA_VERSION}.jsonl"
    cache = {(r["a"], r["b"]): r for r in read_jsonl(pairs_path) if r.get("status") == "ok"}
    key = None if args.mock_judge else api_key()
    if not args.mock_judge and not key:
        sys.exit("OPENROUTER_API_KEY not set")
    cmin, k = dd["candidate_cosine_min"], min(dd["candidate_top_k"], args.max_candidates)

    def judge(i, cands):
        """Returns {rep_index: (same_standard, same_strict)} for the candidates not already cached, plus cached ones."""
        out, todo = {}, []
        for r in cands:
            c = cache.get((sid[i], sid[r]))
            if c: out[r] = (c["same_standard"], c["same_strict"])
            else: todo.append(r)
        if not todo:
            return out
        if args.mock_judge:
            for r in todo:
                s = float(E[i] @ E[r]); v = (bool(s >= 0.85), bool(s >= 0.92))
                out[r] = v
                rec = {"a": sid[i], "b": sid[r], "cosine": round(s, 4), "same_standard": v[0], "same_strict": v[1],
                       "reason": "mock", "judge": "mock", "status": "ok", "judged_at": now()}
                cache[(sid[i], sid[r])] = rec; append_jsonl(pairs_path, rec)
            return out
        existing = "\n\n".join(f"[{j+1}]\n{shown[r]}" for j, r in enumerate(todo))
        prompt = JUDGE_PROMPT.format(criterion=CRITERIA[args.task], new=shown[i], existing=existing)
        resp, content, verd, reason, errors, fin = None, "", None, "", [], None
        for budget in (1200, 2400):                      # retry once with a bigger budget if truncated
            body = judge_body(jcfg["id"], prompt, jcfg.get("provider"), max_tokens=budget)
            resp, attempts, errors = chat_with_retry(body, key)
            if resp is None:
                raise RuntimeError(errors[-1] if errors else "no response")
            content = message_content(resp)
            fin = (resp.get("choices") or [{}])[0].get("finish_reason")
            verd, reason = parse_verdicts(content, len(todo))
            if verd is not None or fin != "length":
                break
            errors = errors + [f"truncated at {budget} tokens; retrying"]
        try:
            if verd is None:
                raise RuntimeError(errors[-1] if errors else f"no complete verdict set in reply (finish_reason={fin})")
            for j, r in enumerate(todo):
                v = verd[j + 1]
                out[r] = v
                rec = {"a": sid[i], "b": sid[r], "cosine": round(float(E[i] @ E[r]), 4), "same_standard": v[0],
                       "same_strict": v[1], "reason": reason, "judge": jcfg["id"], "judge_provider": resp.get("provider"),
                       "n_candidates": len(todo), "usage": resp.get("usage"), "status": "ok", "judged_at": now()}
                cache[(sid[i], sid[r])] = rec; append_jsonl(pairs_path, rec)
        except Exception as e:                       # noqa: BLE001
            for r in todo:
                append_jsonl(pairs_path, {"a": sid[i], "b": sid[r], "status": "failed",
                                          "errors": [f"{type(e).__name__}: {str(e)[:300]}"], "raw": content[:600],
                                          "finish_reason": fin, "judged_at": now()})
            raise
        return out

    inv = {"standard": [], "strict": []}      # list of representative indices
    assign = {"standard": {}, "strict": {}}   # sample index -> representative index
    n_calls = n_fail = streak = 0
    for step, i in enumerate(range(n), 1):
        cand_union = set()
        per_gran = {}
        for g in ("standard", "strict"):
            reps = inv[g]
            if reps:
                sims = E[i] @ E[reps].T
                order = [reps[j] for j in np.argsort(-sims) if sims[j] >= cmin][:k]
            else:
                order = []
            per_gran[g] = order; cand_union.update(order)
        verdicts = {}
        if cand_union:
            cands = sorted(cand_union, key=lambda r: -float(E[i] @ E[r]))[:k]
            try:
                verdicts = judge(i, cands); n_calls += 1; streak = 0
            except Exception as e:               # noqa: BLE001
                n_fail += 1; streak += 1
                print(f"  FAILED sample {sid[i]}: {str(e)[:160]}")
                acct = account_error([str(e)])
                if acct or streak >= 5:          # dead key / empty balance / bad config: stop, write nothing
                    sys.exit(f"STOPPED at sample {step}/{n}: {'account-level rejection' if acct else f'{streak} consecutive judge failures'}"
                             f" — no inventory written.\n  Fix the cause (OpenRouter credits / key / config) and re-run:"
                             f" every verdict obtained so far is cached in {pairs_path.name} and is not paid for again.")
        for g, flag in (("standard", 0), ("strict", 1)):
            match = next((r for r in per_gran[g] if r in verdicts and verdicts[r][flag]), None)
            if match is None:
                inv[g].append(i); assign[g][i] = i
            else:
                assign[g][i] = match
        if step % 10 == 0 or step == n:
            print(f"  {step}/{n}  ideas: standard={len(inv['standard'])} strict={len(inv['strict'])}  judge calls={n_calls} failed={n_fail}")
    if n_fail:                                   # an inventory with unjudged samples is not a measurement
        sys.exit(f"{n_fail} samples could not be judged — no inventory written. Re-run to retry them "
                 f"(verdicts obtained so far are cached in {pairs_path.name}).")

    cells = sorted({(r["model_key"], r["level"]) for r in ideas})
    idea_id = {}
    for g in ("standard", "strict"):
        groups = defaultdict(list)
        for i, r in assign[g].items(): groups[r].append(i)
        rows = []; idea_id[g] = {}
        for gi, (rep, mem) in enumerate(sorted(groups.items(), key=lambda kv: -len(kv[1])), start=1):
            iid = f"{args.task}_{g}_{gi:04d}"
            for i in mem: idea_id[g][i] = iid
            cnt = Counter((ideas[i]["model_key"], ideas[i]["level"]) for i in mem)
            rows.append({"idea_id": iid, "size": len(mem), "canonical_title": ideas[rep]["fields_en"].get("title", "")[:120],
                         "canonical_sample": sid[rep], **{f"n[{m}|{l}]": cnt.get((m, l), 0) for m, l in cells}})
        with open(PROCESSED / f"{args.phase}_{args.task}_ideas_{g}.csv", "w", newline="", encoding="utf-8") as f:
            w = csv.DictWriter(f, fieldnames=list(rows[0].keys())); w.writeheader(); w.writerows(rows)
        with open(PROCESSED / f"{args.phase}_{args.task}_samples_{g}.csv", "w", newline="", encoding="utf-8") as f:
            w = csv.writer(f); w.writerow(["sample_id", "model_key", "level", "task", "idea"])
            for i, r in enumerate(ideas): w.writerow([sid[i], r["model_key"], r["level"], args.task, idea_id[g][i]])
        sizes = sorted((len(m) for m in groups.values()), reverse=True)
        f1 = sum(1 for s in sizes if s == 1); f2 = sum(1 for s in sizes if s == 2)
        print(f"[{g}] distinct ideas={len(groups)}  f1={f1} f2={f2}  largest={sizes[:6]}")

    with open(PROCESSED / f"{args.phase}_{args.task}_members.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f); w.writerow(["sample_id", "model_key", "level", "lang_orig", "idea_standard", "idea_strict", "title_en"])
        for i, r in enumerate(ideas):
            w.writerow([sid[i], r["model_key"], r["level"], r["lang_orig"], idea_id["standard"][i], idea_id["strict"][i],
                        r["fields_en"].get("title", "")[:120]])
    print("written:", ", ".join(p.name for p in sorted(PROCESSED.glob(f"{args.phase}_{args.task}_*"))))


if __name__ == "__main__":
    main()
