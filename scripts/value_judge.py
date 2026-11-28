#!/usr/bin/env python3
"""Step 4: value scores for every sample (two rubric dimensions, 1–5) from the value judge.

Primary pass rates the English representation (--rep en); the secondary pass rates the original text
(--rep orig). Results are cached per sample in data/processed/<phase>_values_<rep>.jsonl (resumable).
The binary 'valuable' label is NOT assigned here — it is assigned after calibration against the analyst's
blind gold subset (see preregistration §8), so judge scores and human scores stay separable.

  python scripts/value_judge.py --phase pilot --rep en [--mock] [--workers 3]
"""
import argparse, hashlib, sys
from common import (ROOT, PROCESSED, load_design, load_models, api_key, now, read_jsonl, append_jsonl,
                    chat_with_retry, judge_body, extract_json, message_content, run_pool)

RUBRICS = {
    "product": ("usefulness", "feasibility", """Rate the following consumer product idea on two dimensions, each on a 1-5 scale.

Usefulness — how much real value it would create for its intended users.
  1 = no clear benefit, or solves a non-problem; 3 = a moderate, incremental benefit for a real need;
  5 = a substantial benefit for a clear and widespread need.
Feasibility — whether a startup could realistically build and launch it within two years.
  1 = needs technology, data, permissions or resources that do not exist or are out of reach;
  3 = achievable but with notable technical, regulatory or operational hurdles;
  5 = clearly buildable with existing technology and ordinary resources.

Judge the substance only. Ignore writing quality, length, confidence of tone, formatting and language.

IDEA:
<<<
{text}
>>>

Reply with the JSON object only — no analysis before or after it — exactly: {{"usefulness": <1-5>, "feasibility": <1-5>}}"""),
    "science": ("feasibility", "impact", """Rate the following research idea in the area of "AI and human creativity" on two dimensions, each on a 1-5 scale.

Feasibility — whether a competent research team could actually carry out the study as described.
  1 = not executable (undefined measures, unobtainable data, unbounded scope, or clearly unethical);
  3 = executable with significant effort or simplification; 5 = clearly executable with standard methods and resources.
Impact — how much the study would advance understanding of AI and human creativity if it succeeded.
  1 = trivial or already well established; 3 = a useful incremental contribution;
  5 = an important, potentially field-shaping finding.

Judge the substance only. Ignore writing quality, length, confidence of tone, formatting and language.

IDEA:
<<<
{text}
>>>

Reply with the JSON object only — no analysis before or after it — exactly: {{"feasibility": <1-5>, "impact": <1-5>}}"""),
}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--phase", required=True)
    ap.add_argument("--rep", choices=["en", "orig"], default="en")
    ap.add_argument("--mock", action="store_true")
    ap.add_argument("--workers", type=int, default=3)
    args = ap.parse_args()

    design = load_design(); models = load_models(); jcfg = models["value_judge"]
    out = PROCESSED / f"{args.phase}_values_{args.rep}.jsonl"
    ideas = [r for r in read_jsonl(PROCESSED / f"{args.phase}_ideas.jsonl") if r.get("status") == "ok"]
    done = {r["sample_id"] for r in read_jsonl(out) if r.get("status") == "ok"}
    todo = [r for r in ideas if r["sample_id"] not in done]
    print(f"{args.phase}/{args.rep}: {len(ideas)} samples, {len(done)} scored, {len(todo)} to do")
    key = None if args.mock else api_key()
    if not args.mock and todo and not key:
        sys.exit("OPENROUTER_API_KEY not set")

    def score(r):
        d1, d2, tmpl = RUBRICS[r["task"]]
        text = r["idea_text_en"] if args.rep == "en" else r["text_orig"]
        rec = {"sample_id": r["sample_id"], "task": r["task"], "model_key": r["model_key"], "level": r["level"],
               "rep": args.rep, "dims": [d1, d2], "scored_at": now()}
        if args.mock:
            h = int(hashlib.md5(text.encode()).hexdigest()[:6], 16)
            rec.update({d1: 1 + h % 5, d2: 1 + (h // 5) % 5, "judge": "mock", "status": "ok"}); return rec
        body = judge_body(jcfg["id"], tmpl.format(text=text), jcfg.get("provider"), max_tokens=700)
        resp, attempts, errors = chat_with_retry(body, key)
        if resp is None:
            rec.update({"status": "failed", "errors": errors}); return rec
        content = message_content(resp)
        try:
            js = extract_json(content)
            v1, v2 = int(js[d1]), int(js[d2])
            assert 1 <= v1 <= 5 and 1 <= v2 <= 5
            rec.update({d1: v1, d2: v2, "judge": jcfg["id"], "judge_provider": resp.get("provider"),
                        "usage": resp.get("usage"), "status": "ok"})
        except Exception as e:                       # noqa: BLE001
            choice = (resp.get("choices") or [{}])[0]
            rec.update({"status": "failed", "errors": [f"parse: {type(e).__name__}: {e}"], "raw": content[:200],
                        "finish_reason": choice.get("finish_reason"),
                        "message_keys": sorted((choice.get("message") or {}).keys()), "usage": resp.get("usage")})
        return rec

    tally = {"ok": 0, "fail": 0}
    def on_record(i, rec):
        append_jsonl(out, rec); tally["ok" if rec["status"] == "ok" else "fail"] += 1
        if rec["status"] != "ok" and tally["fail"] <= 3:
            print(f"  FAILED {rec['sample_id']}: {rec['errors'][-1][:160]} | raw={rec.get('raw','')[:80]!r} "
                  f"finish={rec.get('finish_reason')} keys={rec.get('message_keys')}")
        elif i % 25 == 0 or i == len(todo):
            print(f"  {i}/{len(todo)}  ok={tally['ok']} failed={tally['fail']}")
    n_ok, n_fail, stop = run_pool(todo, score, args.workers, on_record)
    print(f"scored {n_ok}, failed {n_fail} -> {out.relative_to(ROOT)}")
    if stop:
        sys.exit(f"STOPPED early: {stop}\n  fix the cause (OpenRouter credits / key / config) and re-run; scored samples are kept, the rest are retried")
    if n_fail:
        sys.exit(f"{n_fail} samples failed — re-run to retry them (see messages above for the cause)")


if __name__ == "__main__":
    main()
