"""Shared helpers for the pipeline: config loading, OpenRouter calls, output parsing, JSONL io."""
import json, os, random, re, time
import concurrent.futures as cf
from datetime import datetime, timezone
from pathlib import Path

import requests, yaml
from dotenv import load_dotenv

ROOT = Path(__file__).resolve().parents[1]
CONFIG = ROOT / "config"
RAW = ROOT / "data" / "raw"
PROCESSED = ROOT / "data" / "processed"
OPENROUTER_URL = "https://openrouter.ai/api/v1/chat/completions"

CJK = re.compile(r"[一-鿿]")


def load_yaml(p):
    return yaml.safe_load(open(p, encoding="utf-8"))


def load_design():
    return load_yaml(CONFIG / "design.yaml")


def load_models():
    m = load_yaml(CONFIG / "models.yaml")
    flat = {}
    for group in ("generators", "replication", "optional_tier_contrast", "judges"):
        flat.update(m.get(group) or {})
    return flat


def api_key():
    load_dotenv(ROOT / ".env")
    return os.getenv("OPENROUTER_API_KEY")


def now():
    return datetime.now(timezone.utc).isoformat()


def read_jsonl(path):
    path = Path(path)
    if not path.exists():
        return []
    return [json.loads(l) for l in open(path, encoding="utf-8") if l.strip()]


def append_jsonl(path, rec):
    with open(path, "a", encoding="utf-8") as f:
        f.write(json.dumps(rec, ensure_ascii=False) + "\n")


def cjk_share(text):
    return len(CJK.findall(text)) / max(1, len(text))


class RetryableError(RuntimeError):
    """429 / 5xx / network: worth retrying with backoff."""
    def __init__(self, msg, retry_after=None):
        super().__init__(msg)
        self.retry_after = retry_after


class FatalAPIError(RuntimeError):
    """4xx other than 429: the request itself is rejected — retrying cannot help. Carries the server's reason."""


def chat(body, key, title="llm-idea-space", timeout=120):
    """One OpenRouter chat completion. RetryableError on 429/5xx (honours Retry-After), FatalAPIError on other 4xx."""
    headers = {"Authorization": f"Bearer {key}", "Content-Type": "application/json", "X-Title": title}
    r = requests.post(OPENROUTER_URL, headers=headers, json=body, timeout=timeout)
    if r.status_code == 429 or r.status_code >= 500:
        ra = r.headers.get("Retry-After")
        try:
            ra = float(ra) if ra is not None else None
        except ValueError:
            ra = None
        raise RetryableError(f"HTTP {r.status_code}: {r.text[:300]}", retry_after=ra)
    if r.status_code >= 400:
        raise FatalAPIError(f"HTTP {r.status_code}: {r.text[:600]}")
    js = r.json()
    if "choices" not in js:                      # OpenRouter can return 200 with an error object
        raise FatalAPIError(f"no choices in response: {str(js)[:600]}")
    return js


def chat_with_retry(body, key, title="llm-idea-space", max_attempts=6):
    """Returns (response_json, attempts, errors). Backs off on retryable errors; fails fast on fatal ones."""
    errors = []
    for attempt in range(1, max_attempts + 1):
        try:
            return chat(body, key, title), attempt, errors
        except FatalAPIError as e:
            errors.append(f"attempt {attempt}: {e}")
            return None, attempt, errors
        except RetryableError as e:
            errors.append(f"attempt {attempt}: {e}")
            wait = e.retry_after if e.retry_after else min(90, 3 * 2 ** attempt)
            time.sleep(wait + random.random() * 2)
        except Exception as e:                       # noqa: BLE001  (timeouts, connection resets)
            errors.append(f"attempt {attempt}: {type(e).__name__}: {str(e)[:300]}")
            if attempt < max_attempts:
                time.sleep(min(60, 2 ** attempt) + random.random())
    return None, max_attempts, errors


ACCOUNT_ERRORS = ("HTTP 401", "HTTP 402", "HTTP 403")   # key / credits / permissions: every further request fails the same way


def account_error(errors):
    """The last error message if it is an account-level rejection (invalid key, no credits, forbidden), else None.
    Callers stop instead of working through their queue: 2026-10-11 the value judge walked 850 samples into
    HTTP 402 'would exceed your available credits' before being interrupted."""
    if errors and any(code in str(errors[-1]) for code in ACCOUNT_ERRORS):
        return str(errors[-1])
    return None


def run_pool(items, fn, workers, on_record, break_after=5):
    """Run fn(item) -> record over items with a bounded thread pool (at most 2×workers queued), calling
    on_record(i, rec) as results arrive. A record with status != 'ok' is a failure. Stops early — cancelling
    queued work — on an account-level rejection or after `break_after` consecutive failures, so a dead key
    or an empty balance costs seconds, not a pass over the whole phase. Returns (n_ok, n_fail, stop_reason)."""
    n_ok = n_fail = streak = done = 0; stop = None
    with cf.ThreadPoolExecutor(workers) as ex:
        it = iter(items); futs = set()
        def submit():
            item = next(it, None)
            if item is not None: futs.add(ex.submit(fn, item))
        for _ in range(workers * 2): submit()
        while futs and not stop:
            finished, futs = cf.wait(futs, return_when=cf.FIRST_COMPLETED)
            for fut in finished:
                rec = fut.result(); done += 1
                on_record(done, rec)
                if rec.get("status") == "ok":
                    n_ok += 1; streak = 0
                else:
                    n_fail += 1; streak += 1
                    acct = account_error(rec.get("errors"))
                    if acct: stop = f"account-level rejection — {acct[:300]}"
                    elif streak >= break_after: stop = f"{streak} consecutive failures — last: {str((rec.get('errors') or ['?'])[-1])[:300]}"
            if not stop:
                for _ in finished: submit()
        if stop:
            ex.shutdown(cancel_futures=True)
    return n_ok, n_fail, stop


def judge_body(model_id, prompt, provider=None, max_tokens=400, temperature=0.0):
    """Judge / translator request. No `reasoning` block: these models are used plainly, at temperature 0."""
    body = {"model": model_id, "messages": [{"role": "user", "content": prompt}],
            "temperature": temperature, "max_tokens": max_tokens}
    if provider:
        body["provider"] = {"only": [provider], "allow_fallbacks": False}
    return body


def message_content(resp):
    """Text of the first choice, or '' — content can be None (e.g., refusal / empty completion)."""
    try:
        msg = resp["choices"][0]["message"]
    except (KeyError, IndexError, TypeError):
        return ""
    c = msg.get("content")
    if isinstance(c, list):                       # some providers return content parts
        c = "".join(part.get("text", "") for part in c if isinstance(part, dict))
    return c or ""


def extract_json(text):
    """Return the LAST complete top-level JSON object in `text` (models sometimes write analysis first).
    Raises ValueError if none is complete (e.g., the reply was truncated)."""
    if not text:
        raise ValueError("empty reply")
    objs, depth, start, in_str, esc = [], 0, None, False, False
    for i, ch in enumerate(text):
        if in_str:
            if esc: esc = False
            elif ch == "\\": esc = True
            elif ch == '"': in_str = False
            continue
        if ch == '"': in_str = True
        elif ch == "{":
            if depth == 0: start = i
            depth += 1
        elif ch == "}" and depth > 0:
            depth -= 1
            if depth == 0 and start is not None:
                objs.append(text[start:i + 1]); start = None
    for cand in reversed(objs):
        try:
            return json.loads(cand)
        except json.JSONDecodeError:
            continue
    raise ValueError("no complete JSON object in reply" + (" (truncated?)" if depth > 0 else ""))


# ---------- output parsing ----------
FIELD_MAP = {"title": ["Title", "标题"], "idea": ["Idea", "创意"],
             "purpose": ["Purpose", "目的"], "method": ["Method", "方法"]}


def parse_fields(text):
    """Split a formatted reply into fields. Works on English or Chinese labels. Missing -> ''."""
    out = {}
    labels = [(k, lab) for k, labs in FIELD_MAP.items() for lab in labs]
    pattern = re.compile(r"^\s*\**(" + "|".join(re.escape(l) for _, l in labels) + r")\**\s*[:：]\s*", re.M)
    hits = list(pattern.finditer(text))
    for i, h in enumerate(hits):
        lab = h.group(1)
        key = next(k for k, l in labels if l == lab)
        end = hits[i + 1].start() if i + 1 < len(hits) else len(text)
        out[key] = text[h.end():end].strip().strip("*").strip()
    return out


def idea_text(fields):
    """Canonical single-string representation used for embedding and judging."""
    parts = [fields.get("title", "")]
    for k in ("idea", "purpose", "method"):
        if fields.get(k):
            parts.append(f"{k.capitalize()}: {fields[k]}")
    return "\n".join(p for p in parts if p).strip()
