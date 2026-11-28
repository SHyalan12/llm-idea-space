#!/usr/bin/env python3
"""One figure with every model side by side, ordered by the manipulated factor: the three main-phase generators
plus the untouched-data replication model, from their results folders.

  python3 scripts/fig_combined.py                      # results/combined/fig1_divergence_all_models.png (+ gain)
"""
import csv, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(ROOT / "scripts"))
from figures import fig_divergence

rows = []
for phase in ("main", "replication"):
    p = ROOT / "results" / phase / "comparisons.csv"
    if p.exists(): rows += list(csv.DictReader(open(p, encoding="utf-8")))
if not rows: sys.exit("no comparisons.csv found")
out = ROOT / "results" / "combined"; out.mkdir(parents=True, exist_ok=True)
models = ["gpt_luna", "gemini_flash", "deepseek_flash", "qwen_plus"]
models = [m for m in models if any(r["model"] == m for r in rows)]
tasks = ["product", "science"]
fig_divergence(out, rows, tasks, models, name="fig1_divergence_all_models.png")
fig_divergence(out, rows, tasks, models, key="gain", ylabel="New ideas the batch adds to L0 English\n(expected count)", name="fig1b_gain_all_models.png")
print(f"written: {out.relative_to(ROOT)}/ ({', '.join(models)})")
