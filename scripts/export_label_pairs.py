#!/usr/bin/env python3
"""Step 3: export a blind pair-labelling workbook for the analyst, and (later) score the judge against it.

  python scripts/export_label_pairs.py --phase pilot            # writes data/processed/<phase>_label_pairs.xlsx + _key.csv
  python scripts/export_label_pairs.py --phase pilot --evaluate # after labelling: judge precision/recall, cutoff

Pairs are drawn from the adjudicated candidate pairs of BOTH tasks, stratified by cosine bin × pair type
(en-en, zh-zh, en-zh by original language), shuffled, and shown without any condition, cosine or judge
information. The key file maps pair_id -> sample ids / cosine / judge verdicts and must not be opened
while labelling.
"""
import argparse, csv, random, sys
from collections import defaultdict
from pathlib import Path
from common import ROOT, PROCESSED, load_design, read_jsonl, append_jsonl

BINS = [(0.55, 0.70), (0.70, 0.85), (0.85, 1.01)]


def pair_type(la, lb):
    return "-".join(sorted([la, lb]))


def has_labels(path, sheet, first_col, last_col):
    """True if any value has been entered in the label columns (so the workbook must not be regenerated)."""
    from openpyxl import load_workbook
    try:
        ws = load_workbook(path, read_only=True)[sheet]
    except Exception:                                # unreadable / unexpected layout: keep it, be safe
        return True
    for row in ws.iter_rows(min_row=2, min_col=first_col, max_col=last_col, values_only=True):
        if any(v not in (None, "") for v in row):
            return True
    return False


def export(phase, target, seed=20260930, force=False):
    out = PROCESSED / f"{phase}_label_pairs.xlsx"
    if out.exists() and not force:
        if has_labels(out, "Pairs", 6, 7):
            print(f"{out.relative_to(ROOT)} already exists and has labels — keeping it. Use --force to regenerate.")
            return
        print(f"{out.relative_to(ROOT)} exists but is unlabelled — regenerating from the current verdict cache.")
    ideas = {r["sample_id"]: r for r in read_jsonl(PROCESSED / f"{phase}_ideas.jsonl") if r.get("status") == "ok"}
    pairs = []
    for task in load_design()["tasks"]:
        from dedup import CRITERIA_VERSION
        src = PROCESSED / f"{phase}_{task}_pairs_{CRITERIA_VERSION}.jsonl"
        if not src.exists():
            src = next(iter(sorted(PROCESSED.glob(f"{phase}_{task}_pairs*.jsonl"))), src)
        for r in read_jsonl(src):
            if r.get("status") == "ok" and r["a"] in ideas and r["b"] in ideas:
                pairs.append({**r, "task": task})
    if not pairs:
        sys.exit("no adjudicated pairs yet — run dedup.py first")
    strata = defaultdict(list)
    for p in pairs:
        b = next(i for i, (lo, hi) in enumerate(BINS) if lo <= p["cosine"] < hi) if p["cosine"] >= BINS[0][0] else 0
        strata[(b, pair_type(ideas[p["a"]]["lang_orig"], ideas[p["b"]]["lang_orig"]))].append(p)
    rng = random.Random(seed)
    per = max(1, target // max(1, len(strata)))
    chosen = []
    for k, lst in sorted(strata.items()):
        rng.shuffle(lst); chosen += lst[:per]
    rng.shuffle(chosen)
    chosen = chosen[:target]

    from openpyxl import Workbook
    from openpyxl.styles import Font, Alignment, PatternFill, Border, Side
    from openpyxl.worksheet.datavalidation import DataValidation
    F = Font(name="Arial", size=10); FB = Font(name="Arial", size=10, bold=True)
    HF = Font(name="Arial", size=10, bold=True, color="FFFFFF"); HFILL = PatternFill("solid", fgColor="1F3864")
    EDIT = PatternFill("solid", fgColor="FFF7DB"); WRAP = Alignment(vertical="top", wrap_text=True)
    thin = Side(style="thin", color="BFBFBF"); B = Border(left=thin, right=thin, top=thin, bottom=thin)

    wb = Workbook(); ins = wb.active; ins.title = "Instructions"
    ins.column_dimensions["A"].width = 110
    lines = [
        ("Blind pair labelling — same idea or not?", Font(name="Arial", size=13, bold=True)),
        ("Purpose: these labels calibrate the automatic idea-identification step and measure its accuracy. Label before looking at any condition-level result.", F),
        ("Criterion (standard): A and B are the SAME idea if they share the same primary mechanism, action, target and causal logic. Wording, examples, named brands/cities/institutions or level of detail do not make a new idea.", F),
        ("Criterion (strict): additionally mark DIFFERENT if the target user group or application domain differs even though the mechanism is the same.", F),
        ("How: read the two proposals (originals; an English rendering is shown next to Chinese ones), then fill the two yellow columns with Y or N. Add a short note only when the call was hard.", F),
        ("Do not open the _key.csv file until every row is labelled — it contains the automatic verdicts.", FB),
        ("Example row (illustrative, not from the data): A = 'smart scale under pantry containers tracks consumption and warns before food expires'; B = 'label printer that prints use-by dates for opened groceries and suggests recipes' -> standard = N (different mechanism), strict = N.", F),
    ]
    for i, (t, f) in enumerate(lines, start=1):
        c = ins.cell(row=i, column=1, value=t); c.font = f; c.alignment = WRAP
        ins.row_dimensions[i].height = 34 if i > 1 else 22

    ws = wb.create_sheet("Pairs")
    hdr = ["pair_id", "A_text", "A_english", "B_text", "B_english", "same_standard", "same_strict", "note"]
    widths = [9, 60, 60, 60, 60, 14, 12, 30]
    for j, (h, w) in enumerate(zip(hdr, widths), start=1):
        c = ws.cell(row=1, column=j, value=h); c.font = HF; c.fill = HFILL; c.border = B; c.alignment = WRAP
        ws.column_dimensions[chr(64 + j)].width = w
    key_rows = []
    for i, p in enumerate(chosen, start=2):
        a, b = ideas[p["a"]], ideas[p["b"]]
        pid = f"P{i-1:03d}"
        vals = [pid, a["text_orig"], a["text_en"] if a["translated"] else "", b["text_orig"],
                b["text_en"] if b["translated"] else "", "", "", ""]
        for j, v in enumerate(vals, start=1):
            c = ws.cell(row=i, column=j, value=v); c.font = F; c.alignment = WRAP; c.border = B
            if j in (6, 7, 8): c.fill = EDIT
        ws.row_dimensions[i].height = 150
        key_rows.append({"pair_id": pid, "task": p["task"], "a": p["a"], "b": p["b"], "cosine": p["cosine"],
                         "pair_type": pair_type(a["lang_orig"], b["lang_orig"]),
                         "judge_same_standard": p["same_standard"], "judge_same_strict": p["same_strict"]})
    dv = DataValidation(type="list", formula1='"Y,N"', allow_blank=True)
    ws.add_data_validation(dv); dv.add(f"F2:G{len(chosen)+1}")
    ws.freeze_panes = "B2"
    out = PROCESSED / f"{phase}_label_pairs.xlsx"; wb.save(out)
    with open(PROCESSED / f"{phase}_label_pairs_key.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(key_rows[0].keys())); w.writeheader(); w.writerows(key_rows)
    print(f"{len(chosen)} pairs from {len(strata)} strata -> {out.relative_to(ROOT)} (+ _key.csv, keep closed)")


def rejudge(phase, key, mock=False):
    """Judge every labelled pair with the current dedup criterion/prompt (pairwise = one candidate). Cached."""
    from dedup import CRITERIA, JUDGE_PROMPT, CRITERIA_VERSION
    from common import load_models, api_key, chat_with_retry, judge_body, extract_json, message_content, now
    ideas = {r["sample_id"]: r for r in read_jsonl(PROCESSED / f"{phase}_ideas.jsonl") if r.get("status") == "ok"}
    out = PROCESSED / f"{phase}_label_pairs_judged_{CRITERIA_VERSION}.jsonl"
    done = {r["pair_id"]: r for r in read_jsonl(out) if r.get("status") == "ok"}
    todo = [k for k in key.values() if k["pair_id"] not in done]
    if todo and not mock:
        jcfg = load_models()["dedup_judge"]; akey = api_key()
        if not akey: sys.exit("OPENROUTER_API_KEY not set")
    print(f"re-judging {len(todo)} labelled pairs with criterion {CRITERIA_VERSION} ({len(done)} cached)")
    for i, k in enumerate(todo, 1):
        def shown(r):
            return r["idea_text_en"] if r["lang_orig"] != "zh" else f"{r['idea_text_en']}\n--- original (Chinese) ---\n{r['text_orig']}"
        a, b = shown(ideas[k["a"]]), shown(ideas[k["b"]])
        rec = {"pair_id": k["pair_id"], "task": k["task"], "judged_at": now()}
        if mock:
            rec.update({"same_standard": float(k["cosine"]) >= 0.85, "same_strict": float(k["cosine"]) >= 0.92, "status": "ok"})
        else:
            body = judge_body(jcfg["id"], JUDGE_PROMPT.format(criterion=CRITERIA[k["task"]], new=a, existing=f"[1]\n{b}"),
                              jcfg.get("provider"), max_tokens=600)
            resp, _, errors = chat_with_retry(body, akey)
            try:
                js = extract_json(message_content(resp))
                v = js["verdicts"][0]
                rec.update({"same_standard": bool(v["same_standard"]), "same_strict": bool(v["same_strict"]),
                            "reason": str(js.get("reason", ""))[:300], "judge": jcfg["id"], "status": "ok"})
            except Exception as e:                   # noqa: BLE001
                rec.update({"status": "failed", "errors": [f"{type(e).__name__}: {e}"] + errors})
        append_jsonl(out, rec)
        if rec["status"] == "ok": done[rec["pair_id"]] = rec
        if i % 25 == 0: print(f"  {i}/{len(todo)}")
    return done


def evaluate(phase, mock=False):
    from openpyxl import load_workbook
    key = {r["pair_id"]: r for r in csv.DictReader(open(PROCESSED / f"{phase}_label_pairs_key.csv", encoding="utf-8"))}
    judged = rejudge(phase, key, mock)
    ws = load_workbook(PROCESSED / f"{phase}_label_pairs.xlsx", data_only=True)["Pairs"]
    rows = []
    for r in ws.iter_rows(min_row=2, values_only=True):
        pid, hs, hst = r[0], r[5], r[6]
        if pid in key and hs in ("Y", "N") and pid in judged:
            k, j = key[pid], judged[pid]
            rows.append({"type": k["pair_type"], "cos": float(k["cosine"]), "h": hs == "Y",
                         "j": bool(j["same_standard"]), "hst": hst == "Y", "jst": bool(j["same_strict"])})
    if not rows:
        sys.exit("no labelled rows found")

    def prf(items, hkey, jkey):
        tp = sum(1 for x in items if x[hkey] and x[jkey]); fp = sum(1 for x in items if not x[hkey] and x[jkey])
        fn = sum(1 for x in items if x[hkey] and not x[jkey])
        p = tp / (tp + fp) if tp + fp else float("nan"); rc = tp / (tp + fn) if tp + fn else float("nan")
        f = 2 * p * rc / (p + rc) if p + rc else float("nan")
        return p, rc, f
    print(f"labelled pairs: {len(rows)}   human 'same' share: {sum(x['h'] for x in rows)/len(rows):.2f}")
    for gran, hk, jk in (("standard", "h", "j"), ("strict", "hst", "jst")):
        p, rc, f = prf(rows, hk, jk)
        print(f"judge vs human [{gran}]  precision={p:.2f} recall={rc:.2f} F1={f:.2f}")
        for t in sorted({x["type"] for x in rows}):
            sub = [x for x in rows if x["type"] == t]; p, rc, f = prf(sub, hk, jk)
            print(f"   {t:<6} n={len(sub):>3}  precision={p:.2f} recall={rc:.2f} F1={f:.2f}")
    # cosine-only baseline: best F1 cutoff (standard)
    best = max(((c, prf([{**x, 'j': x['cos'] >= c} for x in rows], 'h', 'j')[2]) for c in [i/100 for i in range(50, 100)]),
               key=lambda t: (t[1] if t[1] == t[1] else -1))
    print(f"cosine-only baseline: best cutoff={best[0]:.2f} F1={best[1]:.2f}  (judge should beat this)")


if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("--phase", required=True)
    ap.add_argument("--target", type=int, default=None); ap.add_argument("--evaluate", action="store_true")
    ap.add_argument("--mock", action="store_true"); ap.add_argument("--force", action="store_true")
    a = ap.parse_args()
    if a.evaluate: evaluate(a.phase, a.mock)
    else: export(a.phase, a.target or load_design()["dedup"]["human_pairs_target"], force=a.force)
