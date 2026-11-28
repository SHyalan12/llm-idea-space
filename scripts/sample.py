#!/usr/bin/env python3
"""Independent idea sampling through OpenRouter.

Design guarantees (see docs/preregistration_v0.1.md, "Sampling protocol"):
  * one job = one fresh chat completion with a single user message — no system prompt,
    no shared context, so replications are independent;
  * jobs from ALL cells (model × task × level × replicate) are put in one seeded random order
    and executed interleaved, so API drift over time is not confounded with condition;
  * the provider is pinned per model (provider.only + allow_fallbacks=false) and the provider
    actually returned is logged on every record;
  * the full request body (minus the key), raw response text, usage, latency and attempt
    count are logged to JSONL; the run is resumable (existing successful job_ids are skipped).

Usage
  python scripts/sample.py --phase pilot --dry-run          # list jobs, print sample prompts, no calls
  python scripts/sample.py --phase pilot --mock --limit 20  # exercise the pipeline with canned responses
  python scripts/sample.py --phase pilot                    # real run (needs OPENROUTER_API_KEY in .env)
  python scripts/sample.py --phase main --workers 4
"""
import argparse, json, os, random, sys, time, hashlib
import concurrent.futures as cf
from datetime import datetime, timezone
from pathlib import Path

import requests, yaml
from dotenv import load_dotenv

ROOT = Path(__file__).resolve().parents[1]
CONFIG = ROOT / "config"
RAW = ROOT / "data" / "raw"
OPENROUTER_URL = "https://openrouter.ai/api/v1/chat/completions"


def load_yaml(p):
    return yaml.safe_load(open(p, encoding="utf-8"))


def all_models(models_cfg):
    out = {}
    for group in ("generators", "replication", "optional_tier_contrast", "judges"):
        out.update(models_cfg.get(group) or {})
    return out


def n_for(design, phase, task):
    """n per cell: the frozen n_per_cell, or topup.n_topped_up for tasks listed under topup.applied[phase]
    (pre-registered rule: a cell with coverage < 0.60 after dedup tops up every cell of its task)."""
    topped = (design.get("topup", {}).get("applied") or {}).get(phase) or []
    return design["topup"]["n_topped_up"] if task in topped else design["n_per_cell"][phase]


def build_jobs(design, phase):
    jobs = []
    for mk in design["phases"][phase]["models"]:
        for task in design["tasks"]:
            n = n_for(design, phase, task)
            for level in design["levels"]:
                for r in range(n):
                    jobs.append({
                        "job_id": f"{phase}|{mk}|{task}|{level}|{r:04d}",
                        "phase": phase, "model_key": mk, "task": task, "level": level, "rep": r,
                    })
    random.Random(design["shuffle_seed"]).shuffle(jobs)      # interleave conditions
    return jobs


def read_prompt(design, task, level):
    return (CONFIG / "prompts" / design["prompt_files"][task][level]).read_text(encoding="utf-8").strip()


def request_body(design, mcfg, prompt):
    s = design["sampling"]
    body = {
        "model": mcfg["id"],
        "messages": [{"role": "user", "content": prompt}],
        "temperature": s["temperature"],
        "top_p": s["top_p"],
        "max_tokens": mcfg.get("max_tokens", s["max_tokens"]),      # per-model override (mandatory-reasoning endpoints)
    }
    reasoning = mcfg["reasoning"] if "reasoning" in mcfg else s.get("reasoning")   # per-model override wins
    if reasoning is not None:
        body["reasoning"] = reasoning
    prov = {}
    if mcfg.get("provider"):
        prov = {"only": [mcfg["provider"]], "allow_fallbacks": False}
    if mcfg.get("data_collection"):             # e.g. "allow": per-request data policy for this model's host
        prov["data_collection"] = mcfg["data_collection"]
    if prov:
        body["provider"] = prov
    return body


def done_ids(out_path):
    ids = set()
    if out_path.exists():
        for line in open(out_path, encoding="utf-8"):
            try:
                rec = json.loads(line)
                if rec.get("status") == "ok":
                    ids.add(rec["job_id"])
            except json.JSONDecodeError:
                pass
    return ids


def call_openrouter(body, key, title, timeout=120):
    headers = {"Authorization": f"Bearer {key}", "Content-Type": "application/json",
               "X-Title": title}
    r = requests.post(OPENROUTER_URL, headers=headers, json=body, timeout=timeout)
    if r.status_code == 429 or r.status_code >= 500:
        ra = r.headers.get("Retry-After")
        try:
            ra = float(ra) if ra is not None else None
        except ValueError:
            ra = None
        raise RetryableError(f"retryable HTTP {r.status_code}: {r.text[:200]}", retry_after=ra)
    if r.status_code >= 400:
        raise FatalAPIError(f"HTTP {r.status_code}: {r.text[:600]}")
    js = r.json()
    if "choices" not in js:
        raise FatalAPIError(f"no choices in response: {str(js)[:600]}")
    return js


class RetryableError(RuntimeError):
    def __init__(self, msg, retry_after=None):
        super().__init__(msg)
        self.retry_after = retry_after


class FatalAPIError(RuntimeError):
    """4xx other than 429: the request is rejected (bad model id, provider pin, parameter) — retrying cannot help."""


def mock_response(body):
    """Deterministic canned reply so the pipeline can be exercised without network."""
    h = hashlib.md5(json.dumps(body, sort_keys=True).encode()).hexdigest()[:6]
    zh = any("一" <= ch <= "鿿" for ch in body["messages"][0]["content"])
    text = (f"标题：模拟创意 {h}\n创意：这是一条用于测试流水线的占位输出。" if zh
            else f"Title: Mock idea {h}\nIdea: Placeholder output used to test the pipeline.")
    return {"id": f"mock-{h}", "model": body["model"], "provider": "Mock",
            "choices": [{"message": {"content": text}, "finish_reason": "stop"}],
            "usage": {"prompt_tokens": 80, "completion_tokens": 30, "total_tokens": 110}}


def run_job(job, design, mcfg, key, title, mock, max_attempts=6):
    prompt = read_prompt(design, job["task"], job["level"])
    body = request_body(design, mcfg, prompt)
    rec = {**job, "model_id": mcfg["id"], "pinned_provider": mcfg.get("provider"),
           "request": body, "started_at": datetime.now(timezone.utc).isoformat()}
    for attempt in range(1, max_attempts + 1):
        t0 = time.time()
        try:
            resp = mock_response(body) if mock else call_openrouter(body, key, title)
            choice = resp["choices"][0]
            rec.update({
                "status": "ok", "attempt": attempt, "latency_s": round(time.time() - t0, 3),
                "response_id": resp.get("id"), "response_model": resp.get("model"),
                "provider": resp.get("provider"), "finish_reason": choice.get("finish_reason"),
                "text": choice["message"]["content"], "usage": resp.get("usage"),
                "finished_at": datetime.now(timezone.utc).isoformat(),
            })
            return rec
        except FatalAPIError as e:                  # rejected request: record the server's reason and stop
            rec.setdefault("errors", []).append(f"attempt {attempt}: {str(e)[:600]}")
            rec.update({"status": "failed", "fatal": True, "attempt": attempt,
                        "finished_at": datetime.now(timezone.utc).isoformat()})
            return rec
        except RetryableError as e:                 # 429 / 5xx: honour Retry-After, otherwise back off harder
            rec.setdefault("errors", []).append(f"attempt {attempt}: {str(e)[:300]}")
            if attempt < max_attempts:
                time.sleep((e.retry_after if e.retry_after else min(90, 3 * 2 ** attempt)) + random.random() * 2)
        except Exception as e:                      # noqa: BLE001
            rec.setdefault("errors", []).append(f"attempt {attempt}: {type(e).__name__}: {str(e)[:300]}")
            if attempt < max_attempts:
                time.sleep(min(60, 2 ** attempt) + random.random())
    rec.update({"status": "failed", "attempt": max_attempts,
                "finished_at": datetime.now(timezone.utc).isoformat()})
    return rec


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--phase", required=True, choices=["pilot", "main", "replication"])
    ap.add_argument("--dry-run", action="store_true", help="build jobs and show prompts; no calls")
    ap.add_argument("--mock", action="store_true", help="canned responses, no network")
    ap.add_argument("--limit", type=int, default=None, help="run only the first N pending jobs")
    ap.add_argument("--workers", type=int, default=None, help="default: design.yaml sampling.workers")
    ap.add_argument("--out", default=None, help="override output JSONL path")
    args = ap.parse_args()

    load_dotenv(ROOT / ".env")
    design = load_yaml(CONFIG / "design.yaml")
    models = all_models(load_yaml(CONFIG / "models.yaml"))
    title = os.getenv("OPENROUTER_APP_TITLE", "llm-idea-space")

    jobs = build_jobs(design, args.phase)
    out_path = Path(args.out) if args.out else RAW / f"{args.phase}_samples.jsonl"
    out_path.parent.mkdir(parents=True, exist_ok=True)
    pending = [j for j in jobs if j["job_id"] not in done_ids(out_path)]
    if args.limit:
        pending = pending[: args.limit]

    out_disp = out_path.relative_to(ROOT) if out_path.is_relative_to(ROOT) else out_path
    n_cells = len(design["phases"][args.phase]["models"]) * len(design["tasks"]) * len(design["levels"])
    print(f"phase={args.phase}  cells={n_cells}  jobs={len(jobs)}  pending={len(pending)}  out={out_disp}")

    if args.dry_run:
        for task in design["tasks"]:
            for level in design["levels"]:
                if level.endswith("_rep"):
                    continue
                print(f"\n=== {task} / {level} ===\n{read_prompt(design, task, level)}")
        print("\nfirst 8 interleaved jobs:", [j["job_id"] for j in jobs[:8]])
        return

    key = os.getenv("OPENROUTER_API_KEY")
    if not args.mock and not key:
        sys.exit("OPENROUTER_API_KEY not set — copy .env.example to .env")

    workers = args.workers or design["sampling"].get("workers", 2)
    ok = failed = 0
    fatal_streak = {}                      # model_key -> consecutive fatal failures
    tripped = set()                        # models skipped for the rest of this run
    reasons = {}                           # model_key -> first fatal reason
    BREAK_AFTER = 5
    with open(out_path, "a", encoding="utf-8") as f, cf.ThreadPoolExecutor(workers) as ex:
        it = iter(pending); futs = {}
        def submit_next():
            for j in it:
                if j["model_key"] in tripped:
                    continue
                fut = ex.submit(run_job, j, design, models[j["model_key"]], key, title, args.mock)
                futs[fut] = j; return True
            return False
        for _ in range(workers * 2):
            submit_next()
        done_n = 0
        while futs:
            fut = next(cf.as_completed(list(futs)))
            j = futs.pop(fut); rec = fut.result(); done_n += 1
            f.write(json.dumps(rec, ensure_ascii=False) + "\n"); f.flush()
            mk = j["model_key"]
            if rec["status"] == "ok":
                ok += 1; fatal_streak[mk] = 0
            else:
                failed += 1
                if rec.get("fatal"):
                    fatal_streak[mk] = fatal_streak.get(mk, 0) + 1
                    reasons.setdefault(mk, rec["errors"][-1])
                    if fatal_streak[mk] >= BREAK_AFTER and mk not in tripped:
                        tripped.add(mk)
                        print(f"  !! {mk}: {BREAK_AFTER} consecutive rejected requests — skipping its remaining jobs this run.\n"
                              f"     reason: {reasons[mk][:300]}")
            if done_n % 25 == 0:
                print(f"  {done_n}/{len(pending)}  ok={ok} failed={failed}")
            submit_next()
    print(f"done: ok={ok} failed={failed}")
    for mk, why in reasons.items():
        print(f"  {mk}: rejected — {why[:300]}")
    if tripped:
        print("  Fix the configuration (config/models.yaml) and re-run; failed jobs are retried automatically.")


if __name__ == "__main__":
    main()
