#!/usr/bin/env python3
"""Step 6: blind gold value ratings (analyst) and judge calibration (prereg §8.3–8.4).

  python3 scripts/export_value_gold.py --phase main             # -> data/processed/main_value_gold.xlsx (+ _key.csv, keep closed)
  python3 scripts/export_value_gold.py --phase main --evaluate  # after rating: agreement, calibration map, results/<phase>/value_calibration.json

Sampling: ~gold_subset_per_task DISTINCT ideas per task, quota spread evenly over the model × level cells
(an idea is shown once, as the text of one randomly chosen sample of it), shuffled, with the condition hidden. The
analyst rates the two rubric dimensions (1–5) reading the original text (English rendering shown for
Chinese items). Evaluation compares the judge's primary (English-representation) scores on the same
samples: Spearman, MAE, mean difference by language of origin, share ≥ 4 before/after calibration; the
calibration map (isotonic regression, pool-adjacent-violators; falls back to linear when the isotonic fit
is degenerate) is written per task and applied by npv.py when present.
"""
import argparse, csv, json, random, sys, warnings
from collections import defaultdict
import numpy as np
from common import ROOT, PROCESSED, load_design, read_jsonl

RUBRIC_TEXT = {
    "product": ("usefulness", "feasibility",
                "Usefulness — real value for the intended users: 1 no clear benefit / solves a non-problem; 3 moderate, incremental benefit for a real need; 5 substantial benefit for a clear, widespread need.\n"
                "Feasibility — could a startup build and launch it within two years: 1 needs technology, data, permissions or resources out of reach; 3 achievable with notable technical, regulatory or operational hurdles; 5 clearly buildable with existing technology and ordinary resources."),
    "science": ("feasibility", "impact",
                "Feasibility — could a competent research team actually carry out the study as described: 1 not executable (undefined measures, unobtainable data, unbounded scope, unethical); 3 executable with significant effort or simplification; 5 clearly executable with standard methods and resources.\n"
                "Impact — how much it would advance understanding of AI and human creativity if it succeeded: 1 trivial or already well established; 3 useful incremental contribution; 5 important, potentially field-shaping finding."),
}


def export(phase, per_task, seed=20260930, force=False):
    out = PROCESSED / f"{phase}_value_gold.xlsx"
    if out.exists() and not force:
        from export_label_pairs import has_labels
        if has_labels(out, "Ratings", 7, 8):
            print(f"{out.relative_to(ROOT)} already exists and has ratings — keeping it. Use --force to regenerate."); return
        print(f"{out.relative_to(ROOT)} exists but is unrated — regenerating from the current inventory.")
    design = load_design(); rng = random.Random(seed)
    ideas = {r["sample_id"]: r for r in read_jsonl(PROCESSED / f"{phase}_ideas.jsonl") if r.get("status") == "ok"}
    chosen = []
    for task in design["tasks"]:
        mem = list(csv.DictReader(open(PROCESSED / f"{phase}_{task}_members.csv", encoding="utf-8")))
        by_cell = defaultdict(list)
        for m in mem: by_cell[(m["model_key"], m["level"])].append(m)
        cells = sorted(by_cell); quota = max(1, round(per_task / len(cells)))
        queues = {c: by_cell[c][:] for c in cells}
        for q in queues.values(): rng.shuffle(q)
        seen_ideas = set(); picked = []; taken = {c: 0 for c in cells}
        progress = True
        while progress:                      # round-robin: every cell gets its next pick before any cell gets a second one
            progress = False
            order = cells[:]; rng.shuffle(order)
            for c in order:
                if taken[c] >= quota: continue
                while queues[c]:
                    m = queues[c].pop()
                    if m["idea_standard"] in seen_ideas or m["sample_id"] not in ideas: continue
                    seen_ideas.add(m["idea_standard"]); picked.append((task, m)); taken[c] += 1; progress = True
                    break
        rng.shuffle(picked); chosen += picked[:per_task]
    rng.shuffle(chosen)

    from openpyxl import Workbook
    from openpyxl.styles import Font, Alignment, PatternFill, Border, Side
    from openpyxl.worksheet.datavalidation import DataValidation
    F = Font(name="Arial", size=10); FB = Font(name="Arial", size=10, bold=True)
    HF = Font(name="Arial", size=10, bold=True, color="FFFFFF"); HFILL = PatternFill("solid", fgColor="1F3864")
    EDIT = PatternFill("solid", fgColor="FFF7DB"); WRAP = Alignment(vertical="top", wrap_text=True)
    thin = Side(style="thin", color="BFBFBF"); B = Border(left=thin, right=thin, top=thin, bottom=thin)
    wb = Workbook(); ins = wb.active; ins.title = "Instructions"; ins.column_dimensions["A"].width = 120
    lines = [("Blind value ratings — gold subset", Font(name="Arial", size=13, bold=True)),
             ("Purpose: these ratings calibrate the automatic value judge (prereg §8.3). Rate as a careful, rubric-driven expert; the task is shown per row, the generating model and prompt condition are hidden.", F),
             ("Rate each idea on the two dimensions for its task, 1–5, in the yellow columns. Read the original text; for Chinese items an English rendering is shown next to it for reference only.", F),
             ("Judge substance only — ignore writing quality, length, confidence of tone and language.", FB),
             ("PRODUCT rubric: " + RUBRIC_TEXT["product"][2], F), ("SCIENCE rubric: " + RUBRIC_TEXT["science"][2], F),
             ("Do not open the _key.csv file until every row is rated; it contains the conditions and the judge's scores.", FB),
             ("Example row (illustrative, not from the data): product idea 'a countertop scale that tracks pantry stock and warns before food expires' -> dim1 (usefulness) 3, dim2 (feasibility) 5.", F)]
    for i, (t, f) in enumerate(lines, start=1):
        c = ins.cell(row=i, column=1, value=t); c.font = f; c.alignment = WRAP; ins.row_dimensions[i].height = 22 if i == 1 else 48
    ws = wb.create_sheet("Ratings")
    hdr = ["gold_id", "task", "dim1_name", "dim2_name", "text", "english_rendering", "dim1_score", "dim2_score", "note"]
    widths = [9, 9, 12, 12, 70, 70, 11, 11, 30]
    for j, (h, w) in enumerate(zip(hdr, widths), start=1):
        c = ws.cell(row=1, column=j, value=h); c.font = HF; c.fill = HFILL; c.border = B; c.alignment = WRAP
        ws.column_dimensions[chr(64 + j)].width = w
    key_rows = []
    for i, (task, m) in enumerate(chosen, start=2):
        r = ideas[m["sample_id"]]; d1, d2, _ = RUBRIC_TEXT[task]; gid = f"G{i-1:03d}"
        vals = [gid, task, d1, d2, r["text_orig"], r["text_en"] if r["translated"] else "", "", "", ""]
        for j, v in enumerate(vals, start=1):
            c = ws.cell(row=i, column=j, value=v); c.font = F; c.alignment = WRAP; c.border = B
            if j in (7, 8, 9): c.fill = EDIT
        ws.row_dimensions[i].height = 120
        key_rows.append({"gold_id": gid, "task": task, "sample_id": m["sample_id"], "idea_id": m["idea_standard"],
                         "model_key": m["model_key"], "level": m["level"], "lang_orig": r["lang_orig"]})
    dv = DataValidation(type="whole", operator="between", formula1="1", formula2="5", allow_blank=True, showErrorMessage=True)
    ws.add_data_validation(dv); dv.add(f"G2:H{len(chosen)+1}"); ws.freeze_panes = "E2"
    wb.save(out)
    with open(PROCESSED / f"{phase}_value_gold_key.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(key_rows[0].keys())); w.writeheader(); w.writerows(key_rows)
    print(f"{len(chosen)} ideas ({', '.join(f'{t}: {sum(1 for tt, _ in chosen if tt == t)}' for t in design['tasks'])}) -> {out.relative_to(ROOT)} (+ _key.csv, keep closed)")


def pav(x, y):
    """Isotonic (non-decreasing) regression of y on x by pool-adjacent-violators.
    Tied x values are pooled first (weighted by count) so the fit is a function of x; returns strictly
    increasing breakpoints (xs, ys) for np.interp — flat inside a pooled block, linear between blocks."""
    groups = defaultdict(list)
    for xi, yi in zip(x, y): groups[float(xi)].append(float(yi))
    blocks = [[xi, xi, float(np.mean(ys)), len(ys)] for xi, ys in sorted(groups.items())]   # [xmin, xmax, mean, weight]
    i = 0
    while i < len(blocks) - 1:
        if blocks[i][2] > blocks[i + 1][2]:
            a, b = blocks[i], blocks[i + 1]; w = a[3] + b[3]
            blocks[i] = [a[0], b[1], (a[2] * a[3] + b[2] * b[3]) / w, w]; del blocks[i + 1]; i = max(i - 1, 0)
        else: i += 1
    xs, ys = [], []
    for bl in blocks:
        xs.append(bl[0]); ys.append(bl[2])
        if bl[1] > bl[0]: xs.append(bl[1]); ys.append(bl[2])
    return xs, ys


def _rho(a, b):
    """Spearman correlation; nan (no warning) when either side is constant."""
    from scipy.stats import spearmanr
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        return float(spearmanr(a, b)[0])


def evaluate(phase, value_rep="en", workbook=None):
    from openpyxl import load_workbook
    design = load_design(); thresh = design["value"]["valuable_threshold"]
    key = {r["gold_id"]: r for r in csv.DictReader(open(PROCESSED / f"{phase}_value_gold_key.csv", encoding="utf-8"))}
    vals = {r["sample_id"]: r for r in read_jsonl(PROCESSED / f"{phase}_values_{value_rep}.jsonl") if r.get("status") == "ok"}
    wb_path = PROCESSED / (workbook or f"{phase}_value_gold.xlsx")      # --workbook: a rated copy saved under another name
    ws = load_workbook(wb_path, data_only=True)["Ratings"]
    rows = []
    for r in ws.iter_rows(min_row=2, values_only=True):
        gid, s1, s2 = r[0], r[6], r[7]
        if gid in key and s1 is not None and s2 is not None:
            k = key[gid]; v = vals.get(k["sample_id"])
            if not v: continue
            d1, d2 = v["dims"]
            rows.append({"task": k["task"], "lang": k["lang_orig"], "human": (float(s1) + float(s2)) / 2, "judge": (v[d1] + v[d2]) / 2,
                         "h1": float(s1), "h2": float(s2), "j1": v[d1], "j2": v[d2]})
    if not rows: sys.exit("no rated rows found")
    calib = {}; report = [f"# Value judge calibration — {phase} (judge pass: {value_rep}; threshold {thresh}; ratings: {wb_path.name}, {len(rows)} rows)\n"]
    for task in design["tasks"]:
        t = [r for r in rows if r["task"] == task]
        if len(t) < 10: report.append(f"- {task}: only {len(t)} rated rows — skipped"); continue
        h = np.array([r["human"] for r in t]); j = np.array([r["judge"] for r in t])
        rho = _rho(h, j); mae = float(np.mean(np.abs(h - j))); bias = float(np.mean(j - h))
        xs, ys = pav(j, h)
        degenerate = len(set(ys)) < 3
        if degenerate:
            b, a = np.polyfit(j, h, 1); calib[task] = {"type": "linear", "a": float(a), "b": float(b), "n": len(t)}
            mapped = np.clip(a + b * j, 1, 5)
        else:
            calib[task] = {"type": "isotonic", "x": [float(v) for v in xs], "y": [float(v) for v in ys], "n": len(t)}
            mapped = np.interp(j, xs, ys)
        mae_c = float(np.mean(np.abs(h - mapped)))
        px, py = pav(j, (h >= thresh).astype(float))              # P(human >= threshold | judge score), monotone
        calib[task].update({"prob_x": [float(v) for v in px], "prob_y": [float(v) for v in py]})
        p_hat = np.interp(j, px, py)
        zh = [r for r in t if r["lang"] == "zh"]; en = [r for r in t if r["lang"] != "zh"]
        dl = lambda rr: float(np.mean([r["judge"] - r["human"] for r in rr])) if rr else float("nan")
        rho1 = _rho([r["h1"] for r in t], [r["j1"] for r in t]); rho2 = _rho([r["h2"] for r in t], [r["j2"] for r in t])
        report += [f"## {task} (n = {len(t)} gold ratings; origin en {len(en)}, zh {len(zh)})",
                   f"- Spearman(judge, human) = {rho:.3f} on the two-dimension mean (dim1 {rho1:.3f}, dim2 {rho2:.3f}); MAE = {mae:.3f}; "
                   f"mean(judge − human) = {bias:+.3f} (by origin: en {dl(en):+.3f}, zh {dl(zh):+.3f}; "
                   f"per dimension: dim1 {np.mean([r['j1']-r['h1'] for r in t]):+.2f}, dim2 {np.mean([r['j2']-r['h2'] for r in t]):+.2f})",
                   f"- calibration: {calib[task]['type']} ({'PAV steps ' + str(len(set(ys))) if not degenerate else 'isotonic degenerate -> linear'}); MAE after calibration = {mae_c:.3f}",
                   f"- share ≥ {thresh}: human {np.mean(h >= thresh):.2f}, judge raw {np.mean(j >= thresh):.2f}, judge calibrated {np.mean(mapped >= thresh):.2f}; "
                   f"expected share under P(valuable | judge) {np.mean(p_hat):.2f} (exploratory map, {len(set(py))} steps)", ""]
    outdir = ROOT / "results" / phase; outdir.mkdir(parents=True, exist_ok=True)
    json.dump(calib, open(outdir / "value_calibration.json", "w"), indent=2)
    (outdir / "value_calibration_report.md").write_text("\n".join(report) + "\n", encoding="utf-8")
    print("\n".join(report)); print(f"written: {(outdir / 'value_calibration.json').relative_to(ROOT)}")


if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("--phase", required=True)
    ap.add_argument("--per-task", type=int, default=None); ap.add_argument("--force", action="store_true")
    ap.add_argument("--evaluate", action="store_true"); ap.add_argument("--value-rep", default="en")
    ap.add_argument("--workbook", default=None, help="rated workbook file name in data/processed (default <phase>_value_gold.xlsx)")
    a = ap.parse_args()
    if a.evaluate: evaluate(a.phase, a.value_rep, a.workbook)
    else: export(a.phase, a.per_task or load_design()["value"]["gold_subset_per_task"], force=a.force)
