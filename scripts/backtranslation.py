#!/usr/bin/env python3
"""Pre-registered C1 controls (prereg §3 C1(b) and §8.3): back-translation.

100 English originals (L0_en, 50 per task, spread over the three models, seeded) are translated en→zh and back
zh→en with the same translator and prompts the pipeline uses. Each back-translation then goes through the
identical instruments against its own original:
  1. embedding cosine (all-mpnet-base-v2) between original and back-translation — the candidate filter
     (pairs below dedup.candidate_cosine_min are never adjudicated, i.e. are split by construction);
  2. the dedup judge (same JUDGE_PROMPT / criteria v3), back-translation shown exactly like a Chinese item
     (English rendering + Chinese original) against the original as the only inventory idea
     → the FALSE-SPLIT FLOOR: share of pairs judged "different" at each granularity;
  3. the value judge (same rubrics) on original and back-translation → translation-induced value loss.
`--report` (no API) turns the floor into the divergence it can produce: for every model × task the
L0_en_rep cell is re-labelled with a fraction s of samples split into fresh unique ideas and D(L0_en, rep')
is recomputed (200 draws), to be compared with the observed D(L0_en, L2_zh).

  python3 scripts/backtranslation.py --phase main            # API: translate ×2, judge, value (resumable)
  python3 scripts/backtranslation.py --phase main --report   # local: results/<phase>/backtranslation_report.md
"""
import argparse, csv, json, random, sys, collections
import numpy as np
from common import (ROOT, PROCESSED, load_design, load_models, api_key, now, read_jsonl, append_jsonl,
                    chat_with_retry, judge_body, message_content, extract_json, parse_fields, idea_text, run_pool)
from translate import TRANSLATE_PROMPT
from dedup import JUDGE_PROMPT, CRITERIA, parse_verdicts, CRITERIA_VERSION
from value_judge import RUBRICS

EN2ZH_PROMPT = """Translate the following text from English to Chinese.
Rules: translate literally and completely; keep the same structure and line breaks; render the labels as
Title -> 标题, Idea -> 创意, Purpose -> 目的, Method -> 方法; do not add, remove, improve, summarize or explain
anything; keep brand, place and institution names as they are. Output only the translation.

TEXT:
{text}"""


def pick(phase, per_task, seed):
    design = load_design(); rng = random.Random(seed)
    ideas = [r for r in read_jsonl(PROCESSED / f"{phase}_ideas.jsonl") if r.get("status") == "ok" and r["level"] == "L0_en"
             and r.get("format_ok", True)]
    chosen = []
    for task in design["tasks"]:
        by_model = collections.defaultdict(list)
        for r in ideas:
            if r["task"] == task: by_model[r["model_key"]].append(r)
        models = sorted(by_model); k = 0
        for q in by_model.values(): rng.shuffle(q)
        while k < per_task and any(by_model.values()):
            for m in models:
                if by_model[m] and k < per_task: chosen.append(by_model[m].pop()); k += 1
    return chosen


def run(phase, per_task, seed, workers):
    out = PROCESSED / f"{phase}_backtranslation.jsonl"
    done = {r["sample_id"]: r for r in read_jsonl(out) if r.get("status") == "ok"}
    items = [r for r in pick(phase, per_task, seed) if r["sample_id"] not in done]
    print(f"{phase}: back-translation control, {per_task} per task; {len(done)} done, {len(items)} to do")
    if not items: return
    models = load_models(); tcfg = models["translator"]; jcfg = models["dedup_judge"]; vcfg = models["value_judge"]
    key = api_key()
    if not key: sys.exit("OPENROUTER_API_KEY not set")

    def call(cfg, prompt, max_tokens):
        resp, _, errors = chat_with_retry(judge_body(cfg["id"], prompt, cfg.get("provider"), max_tokens=max_tokens), key)
        if resp is None: raise RuntimeError(errors[-1] if errors else "no response")
        return message_content(resp).strip()

    def value(text, task):
        d1, d2, tmpl = RUBRICS[task]
        js = extract_json(call(vcfg, tmpl.format(text=text), 700))
        v1, v2 = int(js[d1]), int(js[d2]); assert 1 <= v1 <= 5 and 1 <= v2 <= 5
        return {d1: v1, d2: v2}

    def work(r):
        rec = {"sample_id": r["sample_id"], "task": r["task"], "model_key": r["model_key"], "text_en": r["text_orig"], "processed_at": now()}
        try:
            rec["text_zh"] = call(tcfg, EN2ZH_PROMPT.format(text=r["text_orig"]), 900)
            rec["text_back"] = call(tcfg, TRANSLATE_PROMPT.format(text=rec["text_zh"]), 900)
            f = parse_fields(rec["text_back"]); rec["idea_text_back"] = idea_text(f) if f else rec["text_back"]
            rec["idea_text_en"] = r["idea_text_en"]
            shown_new = f"{rec['idea_text_back']}\n--- original (Chinese) ---\n{rec['text_zh']}"
            prompt = JUDGE_PROMPT.format(criterion=CRITERIA[r["task"]], new=shown_new, existing=f"[1]\n{r['idea_text_en']}")
            verd, reason = parse_verdicts(call(jcfg, prompt, 1200), 1)
            if verd is None: raise RuntimeError("judge reply without a verdict")
            rec["same_standard"], rec["same_strict"] = verd[1]; rec["judge_reason"] = reason
            rec["value_en"] = value(r["idea_text_en"], r["task"]); rec["value_back"] = value(rec["idea_text_back"], r["task"])
            rec["status"] = "ok"
        except Exception as e:                       # noqa: BLE001
            rec.update({"status": "failed", "errors": [f"{type(e).__name__}: {str(e)[:300]}"]})
        return rec

    tally = {"ok": 0, "fail": 0}
    def on_record(i, rec):
        append_jsonl(out, rec); tally["ok" if rec["status"] == "ok" else "fail"] += 1
        if rec["status"] != "ok": print(f"  FAILED {rec['sample_id']}: {rec['errors'][-1][:160]}")
        elif i % 10 == 0 or i == len(items): print(f"  {i}/{len(items)}  ok={tally['ok']} failed={tally['fail']}")
    n_ok, n_fail, stop = run_pool(items, work, workers, on_record)
    print(f"done: ok={n_ok} failed={n_fail} -> {out.relative_to(ROOT)}")
    if stop: sys.exit(f"STOPPED early: {stop}")
    if n_fail: sys.exit(f"{n_fail} items failed — re-run to retry")
    # embeddings of original vs back-translation (same model as dedup)
    from sentence_transformers import SentenceTransformer
    recs = [r for r in read_jsonl(out) if r.get("status") == "ok" and "cosine" not in r]
    if recs:
        m = SentenceTransformer(load_design()["dedup"]["embedding_model"])
        A = m.encode([r["idea_text_en"] for r in recs], normalize_embeddings=True)
        B = m.encode([r["idea_text_back"] for r in recs], normalize_embeddings=True)
        cos = {r["sample_id"]: float(a @ b) for r, a, b in zip(recs, A, B)}
        allrecs = list(read_jsonl(out))
        with open(out, "w", encoding="utf-8") as f:
            for r in allrecs:
                if r.get("status") == "ok" and r["sample_id"] in cos: r["cosine"] = round(cos[r["sample_id"]], 4)
                f.write(json.dumps(r, ensure_ascii=False) + "\n")
        print(f"cosines written for {len(cos)} items; run --report next")


def report(phase, seed):
    sys.path.insert(0, str(ROOT / "scripts")); from npv import morisita_horn
    design = load_design(); cmin = design["dedup"]["candidate_cosine_min"]
    recs = [r for r in read_jsonl(PROCESSED / f"{phase}_backtranslation.jsonl") if r.get("status") == "ok"]
    if not recs: sys.exit("no completed back-translation records")
    lines = [f"# Back-translation control — {phase} (n = {len(recs)} English originals, en→zh→en, criteria {CRITERIA_VERSION})\n"]
    floors = {}
    for task in design["tasks"]:
        t = [r for r in recs if r["task"] == task]
        if not t: continue
        cos = np.array([r.get("cosine", np.nan) for r in t], float)
        below = np.nanmean(cos < cmin) if np.isfinite(cos).any() else float("nan")
        split_std = np.mean([not r["same_standard"] for r in t]); split_strict = np.mean([not r["same_strict"] for r in t])
        floor = below + (1 - below) * split_std if np.isfinite(below) else split_std   # split by filter OR by judge
        floors[task] = floor
        d1, d2 = RUBRICS[task][:2]
        diff = np.array([(r["value_back"][d1] + r["value_back"][d2]) / 2 - (r["value_en"][d1] + r["value_en"][d2]) / 2 for r in t])
        rng = np.random.default_rng(seed); boots = [rng.choice(diff, len(diff)).mean() for _ in range(2000)]
        lines += [f"## {task} (n = {len(t)})",
                  f"- embedding cosine original vs back-translation: median {np.nanmedian(cos):.3f}, min {np.nanmin(cos):.3f}; "
                  f"share below the candidate cutoff {cmin}: {below:.3f}",
                  f"- dedup judge on adjudicated pairs: judged DIFFERENT (false split) standard {split_std:.3f}, strict {split_strict:.3f}",
                  f"- **false-split floor (filter or judge), standard granularity: {floor:.3f}**",
                  f"- value judge, back-translation − original (two-dimension mean): {diff.mean():+.3f} "
                  f"[{np.percentile(boots, 2.5):+.3f}, {np.percentile(boots, 97.5):+.3f}]; |diff| ≥ 1: {np.mean(np.abs(diff) >= 1):.2f}", ""]
    # what the floor can do to D: split a fraction s of the replicate cell into unique ideas
    lines += ["## Divergence the floor can produce (L0_en vs L0_en_rep with a fraction s of rep samples split into unique ideas; 200 draws)",
              "| task | model | s | D(rep) observed | D(rep, s split) mean [2.5%, 97.5%] | D(L2) observed |", "|---|---|---|---|---|---|"]
    comp = {(r["task"], r["model"], r["level"]): r for r in csv.DictReader(open(ROOT / "results" / phase / "comparisons.csv", encoding="utf-8"))}
    for task in design["tasks"]:
        s = floors.get(task)
        if s is None: continue
        mem = list(csv.DictReader(open(PROCESSED / f"{phase}_{task}_members.csv", encoding="utf-8")))
        for mk in sorted({m["model_key"] for m in mem}):
            base = collections.Counter(m["idea_standard"] for m in mem if m["model_key"] == mk and m["level"] == "L0_en")
            rep = [m["idea_standard"] for m in mem if m["model_key"] == mk and m["level"] == "L0_en_rep"]
            rng = np.random.default_rng(seed); ds = []
            for b in range(200):
                split = [f"__split_{b}_{j}" if rng.random() < s else k for j, k in enumerate(rep)]
                ds.append(1 - morisita_horn(base, collections.Counter(split)))
            lines.append(f"| {task} | {mk} | {s:.3f} | {float(comp[(task, mk, 'L0_en_rep')]['D']):.3f} | {np.mean(ds):.3f} "
                         f"[{np.percentile(ds, 2.5):.3f}, {np.percentile(ds, 97.5):.3f}] | {float(comp[(task, mk, 'L2_zh')]['D']):.3f} |")
    outp = ROOT / "results" / phase / "backtranslation_report.md"; outp.parent.mkdir(parents=True, exist_ok=True)
    outp.write_text("\n".join(lines) + "\n", encoding="utf-8"); print("\n".join(lines)); print(f"written: {outp.relative_to(ROOT)}")


if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("--phase", required=True); ap.add_argument("--per-task", type=int, default=50)
    ap.add_argument("--seed", type=int, default=20260930); ap.add_argument("--workers", type=int, default=2); ap.add_argument("--report", action="store_true")
    a = ap.parse_args()
    if a.report: report(a.phase, a.seed)
    else: run(a.phase, a.per_task, a.seed, a.workers)
