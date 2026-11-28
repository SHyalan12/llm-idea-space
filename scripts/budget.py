#!/usr/bin/env python3
"""Cost and call-count estimate from config/design.yaml + config/models.yaml.

  python scripts/budget.py
"""
from pathlib import Path
import yaml

ROOT = Path(__file__).resolve().parents[1]
design = yaml.safe_load(open(ROOT / "config" / "design.yaml", encoding="utf-8"))
mcfg = yaml.safe_load(open(ROOT / "config" / "models.yaml", encoding="utf-8"))
models = {}
for g in ("generators", "replication", "optional_tier_contrast"):
    models.update(mcfg.get(g) or {})

tin = design["budget_assumptions"]["input_tokens_per_call"]
tout = design["budget_assumptions"]["output_tokens_per_call"]
cells_per_model = len(design["tasks"]) * len(design["levels"])

print(f"{'phase':<12}{'model':<16}{'calls':>7}{'in tok':>10}{'out tok':>10}{'USD':>8}")
grand = 0.0
total_ideas = 0
for phase, spec in design["phases"].items():
    topped = (design.get("topup", {}).get("applied") or {}).get(phase) or []
    for mk in spec["models"]:
        m = models[mk]
        calls = sum((design["topup"]["n_topped_up"] if t in topped else design["n_per_cell"][phase]) * len(design["levels"])
                    for t in design["tasks"])
        cost = (calls * tin * m["price_in"] + calls * tout * m["price_out"]) / 1e6
        grand += cost
        if phase != "pilot":
            total_ideas += calls
        print(f"{phase:<12}{mk:<16}{calls:>7}{calls*tin:>10,}{calls*tout:>10,}{cost:>8.2f}")
print(f"{'':<28}{'generation total':>17}{grand:>17.2f}")

# downstream: translation of zh cells, embedding, LLM dedup adjudication, value judging
j = mcfg["judges"]
zh_share = 1 / len(design["levels"])           # one of the four levels is Chinese
translate_tok = total_ideas * zh_share * 600
dedup_pairs = total_ideas * 20                 # ~20 embedding-nearest candidate pairs per idea
dedup_tok = dedup_pairs * 700
value_tok = total_ideas * 0.4 * 1000           # value judged on distinct ideas (~40% after merging)
t_cost = translate_tok * (j["translator"]["price_in"] * 0.4 + j["translator"]["price_out"] * 0.6) / 1e6
d_cost = dedup_tok * (j["dedup_judge"]["price_in"] * 0.95 + j["dedup_judge"]["price_out"] * 0.05) / 1e6
v_cost = value_tok * (j["value_judge"]["price_in"] * 0.8 + j["value_judge"]["price_out"] * 0.2) / 1e6
print(f"\ndownstream (rough, main+replication = {total_ideas} ideas):")
print(f"  translation zh->en  ~{translate_tok/1e6:.1f}M tok  ${t_cost:.0f}")
print(f"  dedup adjudication  ~{dedup_tok/1e6:.1f}M tok  ${d_cost:.0f}   (Haiku; halve pairs with tighter embedding cutoff)")
print(f"  value judging       ~{value_tok/1e6:.1f}M tok  ${v_cost:.0f}")
print(f"  embeddings: local sentence-transformers model, $0")
print(f"\nballpark total: ${grand + t_cost + d_cost + v_cost:.0f}  (+5.5% OpenRouter credit fee)")
