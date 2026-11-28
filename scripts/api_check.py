#!/usr/bin/env python3
"""API self-check against OpenRouter.

  python3 scripts/api_check.py            # judges + translator (cheap)
  python3 scripts/api_check.py --all      # also every generator / replication model, with the EXACT sampling
                                          # request; a failing generator is retried in diagnostic variants:
                                          #   (b) without the `reasoning` block, (c) without the provider pin,
                                          #   (d) neither — so the offending part is identified in one run.
Prints status, the provider that served the call, reasoning tokens, and the server's error text on rejection.
"""
import argparse, json, sys
import requests
from common import load_design, load_models, api_key, OPENROUTER_URL

ap = argparse.ArgumentParser(); ap.add_argument("--all", action="store_true"); args = ap.parse_args()
key = api_key()
if not key:
    sys.exit("OPENROUTER_API_KEY not set — check .env")
design = load_design(); models = load_models()
PROMPT = "Reply with the single word OK."


def call(body):
    r = requests.post(OPENROUTER_URL, headers={"Authorization": f"Bearer {key}", "Content-Type": "application/json"},
                      json=body, timeout=90)
    try:
        js = r.json()
    except ValueError:
        js = {"raw": r.text[:300]}
    return r.status_code, js


def report(tag, status, js):
    if status == 200 and "choices" in js:
        u = js.get("usage") or {}
        rt = (u.get("completion_tokens_details") or {}).get("reasoning_tokens", 0) or u.get("reasoning_tokens", 0) or 0
        txt = (js["choices"][0]["message"].get("content") or "").strip().replace("\n", " ")[:30]
        print(f"   [ ok ] {tag:<34} served={js.get('provider')}  reasoning_tokens={rt}  reply={txt!r}")
        return True
    err = js.get("error", js)
    print(f"   [FAIL] {tag:<34} HTTP {status}: {json.dumps(err, ensure_ascii=False)[:400]}")
    return False


def gen_body(m, reasoning=True, pin=True, data_collection=None):
    s = design["sampling"]
    body = {"model": m["id"], "messages": [{"role": "user", "content": PROMPT}],
            "temperature": s["temperature"], "top_p": s["top_p"], "max_tokens": 20}
    eff = m["reasoning"] if "reasoning" in m else s.get("reasoning")    # per-model override, as in sample.py
    if reasoning and eff is not None:
        body["reasoning"] = eff
    prov = {}
    if pin and m.get("provider"):
        prov = {"only": [m["provider"]], "allow_fallbacks": False}
    dc = data_collection if data_collection is not None else m.get("data_collection")
    if dc:
        prov["data_collection"] = dc
    if prov:
        body["provider"] = prov
    return body


def judge_like(m):
    body = {"model": m["id"], "messages": [{"role": "user", "content": PROMPT}], "temperature": 0.0, "max_tokens": 5}
    if m.get("provider"):
        body["provider"] = {"only": [m["provider"]], "allow_fallbacks": False}
    return body


judge_keys = [k for k in models if k in ("translator", "dedup_judge", "value_judge")]
gen_keys = [k for k in models if k not in judge_keys] if args.all else []
seen = set()
for k in judge_keys:
    m = models[k]
    if (m["id"], m.get("provider")) in seen: continue
    seen.add((m["id"], m.get("provider")))
    print(f"{k} ({m['id']}, pinned={m.get('provider')})")
    report("judge request", *call(judge_like(m)))
for k in gen_keys:
    m = models[k]
    print(f"{k} ({m['id']}, pinned={m.get('provider')})")
    if report("(a) exact sampling request", *call(gen_body(m))):
        continue
    if report("(e) exact + data_collection=allow", *call(gen_body(m, data_collection="allow"))):
        print("      -> set `data_collection: allow` for this model in config/models.yaml")
        continue
    report("(b) without reasoning block", *call(gen_body(m, reasoning=False)))
    report("(c) without provider pin", *call(gen_body(m, pin=False)))
    report("(d) neither", *call(gen_body(m, reasoning=False, pin=False)))
