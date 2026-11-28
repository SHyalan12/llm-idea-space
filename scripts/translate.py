#!/usr/bin/env python3
"""Step 1 of the analysis pipeline: build the common English representation of every sample.

For each successful sample in data/raw/<phase>_samples.jsonl:
  * parse the formatted reply into fields (title / idea | purpose / method);
  * if the reply's CJK share exceeds design.dedup.translate_if_cjk_share_above, translate it to
    English with the fixed literal-translation prompt (translator model from models.yaml);
  * write one record per sample to data/processed/<phase>_ideas.jsonl with both the original and the
    English text. Resumable (existing sample ids are skipped). --mock skips the API and copies text.

  python scripts/translate.py --phase pilot [--mock] [--workers 2]
"""
import argparse, sys
from common import (ROOT, RAW, PROCESSED, load_design, load_models, api_key, now, read_jsonl,
                    append_jsonl, cjk_share, chat_with_retry, judge_body, parse_fields, idea_text, run_pool)

TRANSLATE_PROMPT = """Translate the following text from Chinese to English.
Rules: translate literally and completely; keep the same structure and line breaks; render the labels as
标题 -> Title, 创意 -> Idea, 目的 -> Purpose, 方法 -> Method; do not add, remove, improve, summarize or explain
anything; keep brand, place and institution names as they are (transliterate if needed). Output only the translation.

TEXT:
{text}"""


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--phase", required=True)
    ap.add_argument("--mock", action="store_true")
    ap.add_argument("--workers", type=int, default=2)
    args = ap.parse_args()

    design = load_design(); models = load_models()
    tcfg = models["translator"]
    thresh = design["dedup"]["translate_if_cjk_share_above"]
    PROCESSED.mkdir(parents=True, exist_ok=True)
    out = PROCESSED / f"{args.phase}_ideas.jsonl"

    raw = [r for r in read_jsonl(RAW / f"{args.phase}_samples.jsonl") if r.get("status") == "ok"]
    latest = {r["job_id"]: r for r in raw}
    done = {r["sample_id"] for r in read_jsonl(out) if r.get("status") == "ok"}   # failed ones are redone
    todo = [r for r in latest.values() if r["job_id"] not in done]
    print(f"{args.phase}: {len(latest)} ok samples, {len(done)} already processed, {len(todo)} to do")

    key = None if args.mock else api_key()
    if not args.mock and not key:
        sys.exit("OPENROUTER_API_KEY not set")

    def work(r):
        text = r["text"].strip()
        share = cjk_share(text)
        rec = {"sample_id": r["job_id"], "phase": r["phase"], "model_key": r["model_key"],
               "task": r["task"], "level": r["level"], "rep": r["rep"],
               "text_orig": text, "cjk_share": round(share, 3), "lang_orig": "zh" if share > thresh else "en",
               "translated": False, "translator": None, "processed_at": now()}
        if share > thresh:
            if args.mock:
                rec["text_en"] = text  # cannot translate offline; keep original so the pipeline runs
            else:
                body = judge_body(tcfg["id"], TRANSLATE_PROMPT.format(text=text), tcfg.get("provider"),
                                  max_tokens=900)
                resp, attempts, errors = chat_with_retry(body, key)
                if resp is None:
                    rec.update({"status": "failed", "errors": errors}); return rec
                rec["text_en"] = resp["choices"][0]["message"]["content"].strip()
                rec["translated"] = True; rec["translator"] = tcfg["id"]; rec["translator_provider"] = resp.get("provider")
        else:
            rec["text_en"] = text
        f = parse_fields(rec["text_en"])
        rec["fields_en"] = f
        rec["idea_text_en"] = idea_text(f) if f else rec["text_en"]
        rec["format_ok"] = bool(f.get("title")) and (bool(f.get("idea")) or bool(f.get("purpose")))
        rec["status"] = "ok"
        return rec

    tally = {"ok": 0, "fail": 0}
    def on_record(i, rec):
        append_jsonl(out, rec); tally["ok" if rec["status"] == "ok" else "fail"] += 1
        if rec["status"] != "ok":
            print(f"  FAILED {rec['sample_id']}: {rec['errors'][-1][:200]}")
        elif i % 25 == 0 or i == len(todo):
            print(f"  {i}/{len(todo)}  ok={tally['ok']} failed={tally['fail']}")
    n_ok, n_fail, stop = run_pool(todo, work, args.workers, on_record)
    print(f"written {n_ok} ok, {n_fail} failed -> {out.relative_to(ROOT)}")
    if stop:
        sys.exit(f"STOPPED early: {stop}\n  fix the cause (OpenRouter credits / key / config) and re-run; finished items are kept, the rest are retried")
    if n_fail:
        sys.exit(f"{n_fail} translations failed — fix the cause (see messages above) and re-run; failed items are retried")


if __name__ == "__main__":
    main()
