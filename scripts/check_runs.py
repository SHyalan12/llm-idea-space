#!/usr/bin/env python3
"""Sanity checks on a sampling run — run after every phase.

  python scripts/check_runs.py --phase pilot

Reports, per cell: ok / failed counts, mean output tokens (language length comparability),
truncations (finish_reason == length), empty or malformed outputs, reasoning tokens (must be 0),
and — per model — the distribution of providers that actually served the calls versus the
pinned provider (any mismatch is a reproducibility problem: fix pinning and re-run those jobs).
"""
import argparse, json, re
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

ap = argparse.ArgumentParser()
ap.add_argument("--phase", required=True)
ap.add_argument("--path", default=None)
args = ap.parse_args()
path = Path(args.path) if args.path else ROOT / "data" / "raw" / f"{args.phase}_samples.jsonl"

recs = [json.loads(l) for l in open(path, encoding="utf-8") if l.strip()]
# keep the last record per job_id (resumed runs may append a later success)
latest = {}
for r in recs:
    latest[r["job_id"]] = r
recs = list(latest.values())

FORMAT_OK = re.compile(r"^(Title|标题)[:：]", re.M)

cells = defaultdict(lambda: Counter())
tok = defaultdict(list)
providers = defaultdict(Counter)
reason_tok = Counter()
for r in recs:
    key = (r["model_key"], r["task"], r["level"])
    cells[key][r["status"]] += 1
    if r["status"] != "ok":
        continue
    u = r.get("usage") or {}
    tok[key].append(u.get("completion_tokens", 0))
    rt = (u.get("completion_tokens_details") or {}).get("reasoning_tokens") or u.get("reasoning_tokens") or 0
    if rt:
        reason_tok[r["model_key"]] += 1
    if r.get("finish_reason") == "length":
        cells[key]["truncated"] += 1
    if not r.get("text") or not FORMAT_OK.search(r["text"]):
        cells[key]["bad_format"] += 1
    providers[r["model_key"]][(r.get("pinned_provider"), r.get("provider"))] += 1

print(f"{'model':<15}{'task':<9}{'level':<11}{'ok':>4}{'fail':>5}{'trunc':>6}{'badfmt':>7}{'mean_out_tok':>13}")
for key in sorted(cells):
    c = cells[key]; t = tok[key]
    mean_t = sum(t) / len(t) if t else 0
    print(f"{key[0]:<15}{key[1]:<9}{key[2]:<11}{c['ok']:>4}{c['failed']:>5}{c['truncated']:>6}{c['bad_format']:>7}{mean_t:>13.0f}")

print("\nproviders (pinned -> served):")
for mk, cnt in providers.items():
    for (pinned, served), n in cnt.items():
        norm = lambda x: "".join(ch for ch in str(x).lower() if ch.isalnum())
        flag = "" if (pinned is None or norm(served).startswith(norm(pinned))) else "   <-- MISMATCH"
        print(f"  {mk:<15}{str(pinned):<12}-> {str(served):<20}{n:>5}{flag}")

import yaml
_m = yaml.safe_load(open(ROOT / "config" / "models.yaml", encoding="utf-8"))
_allowed = {k for g in ("generators", "replication", "optional_tier_contrast") for k, v in (_m.get(g) or {}).items()
            if "reasoning" in v and v["reasoning"] is None}
unexpected = {k: v for k, v in reason_tok.items() if k not in _allowed}
expected = {k: v for k, v in reason_tok.items() if k in _allowed}
if expected:
    print("\nreasoning tokens present as documented for mandatory-reasoning endpoints (calls with >0):", expected)
if unexpected:
    print("\nWARNING reasoning tokens present where reasoning should be disabled:", unexpected)
if not reason_tok:
    print("\nreasoning tokens: none (as intended)")
