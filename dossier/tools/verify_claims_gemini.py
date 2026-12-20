"""Cross-family claim check: the 2026-12-05 instrument re-run with a Google Gemini model (D14).

Run:  python -B -I dossier/tools/verify_claims_gemini.py <cache_dir> [--limit N] [--item-cap USD]
(--item-cap raises the per-item guard for one run, e.g. to run a single long item that the default skipped.)

Same prompt (VERIFY_SYSTEM), same per-claim input (verify_claims.py source_block) and the same verdict schema as the
Anthropic run, sent to gemini-4-neon with structured JSON output and high thinking. Items: the 80 opaque ids of
item_map_2026-12-05.json (64 real + 16 planted copies, statements from planted_key_2026-12-05.json), plus every live
claim not in that map, as extra real items (ids x001...). One result file per item in
dossier/verification/crossfamily_gemini_2026-12-10/results/; a re-run skips finished items.

Cost guard: priced from each response's usageMetadata at the listed paid rates. No new call is launched once the
running total reaches STOP_AT; an item whose input alone would push it past ITEM_CAP is skipped and reported.
Retries only on HTTP 429/5xx and network errors; a schema or content failure is recorded once, never retried.
The cache (source texts, including the copyrighted 국역) stays outside the project. Records are never edited.
Exit 1 if any item is unresolved.
"""
import importlib.util
import json
import sys
import threading
import time
import urllib.error
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
V = ROOT / "dossier" / "verification"
OUT = V / "crossfamily_gemini_2026-12-10"
MODEL = "gemini-4-neon"
API = "https://generativelanguage.googleapis.com/v1beta/models/"
PRICE_IN, PRICE_OUT = 3.00, 15.00  # USD per 1M tokens, paid Standard; aistudio.google.com/docs/pricing read 2026-12-10
STOP_AT, HARD_CAP, ITEM_CAP = 9.00, 10.00, 0.25
MAX_OUT = 24000
WORKERS = 4

spec = importlib.util.spec_from_file_location("vc", ROOT / "dossier" / "tools" / "verify_claims.py")
VC = importlib.util.module_from_spec(spec)
sys.modules["anthropic"] = type(sys)("anthropic")  # verify_claims imports the SDK at top level; this tool does not use it
spec.loader.exec_module(VC)


def api_key():
    for line in (ROOT / ".env").read_text(encoding="utf-8").splitlines():
        if line.startswith("GOOGLE_GEMINI="):
            return line.split("=", 1)[1].strip().strip("\r").strip().strip('"').strip("'").strip()
    sys.exit("GOOGLE_GEMINI not found in the project .env")


def to_gemini_schema(s):
    """VERDICT_SCHEMA -> the OpenAPI subset Gemini accepts (no additionalProperties)."""
    out = {k: v for k, v in s.items() if k != "additionalProperties"}
    if "properties" in out:
        out["properties"] = {k: to_gemini_schema(v) for k, v in out["properties"].items()}
    if "items" in out:
        out["items"] = to_gemini_schema(out["items"])
    return out


SCHEMA = to_gemini_schema(VC.VERDICT_SCHEMA)


def cost(u):
    return (u.get("promptTokenCount", 0) * PRICE_IN
            + (u.get("candidatesTokenCount", 0) + u.get("thoughtsTokenCount", 0)) * PRICE_OUT) / 1e6


class Transient(Exception):
    pass


def post(key, path, body):
    req = urllib.request.Request(API + path, data=json.dumps(body).encode("utf-8"),
                                 headers={"Content-Type": "application/json", "x-goog-api-key": key})
    try:
        with urllib.request.urlopen(req, timeout=600) as r:
            return json.loads(r.read().decode("utf-8"))
    except urllib.error.HTTPError as e:
        msg = e.read().decode("utf-8", errors="replace")[:500]
        if e.code == 429 or e.code >= 500:
            raise Transient(f"HTTP {e.code}: {msg}")
        raise RuntimeError(f"HTTP {e.code}: {msg}")
    except (urllib.error.URLError, TimeoutError) as e:
        raise Transient(str(e))


def with_backoff(fn, *a):
    for attempt in range(5):
        try:
            return fn(*a)
        except Transient:
            if attempt == 4:
                raise
            time.sleep(10 * 2 ** attempt)


def prompt_text(cache, statement, c):
    """Identical to the user turn built in verify_claims.verify()."""
    parts = [f"CLAIM (field: {c.get('field')}):\n{statement}"]
    q = c.get("qualifiers") or {}
    if q:
        parts.append("Qualifiers: " + json.dumps({k: q[k] for k in ("when", "where", "when_original") if k in q}, ensure_ascii=False))
    if c.get("value") is not None:
        parts.append("Structured value: " + json.dumps(c["value"], ensure_ascii=False))
    for n, ci in enumerate(c.get("citations", []), 1):
        parts.append(f"CITATION {n} (supports: {ci.get('supports')}; read as {ci.get('read_method')})\n"
                     f"Quoted span: {ci.get('quote_original') or '(none)'}\n"
                     f"Gloss: {ci.get('quote_translation') or '(none)'}\nSource text:\n{VC.source_block(cache, ci)}")
    return "\n\n".join(parts)


def items():
    ids = {k: tuple(v) for k, v in json.loads((V / "item_map_2026-12-05.json").read_text(encoding="utf-8")).items()}
    key = json.loads((V / "planted_key_2026-12-05.json").read_text(encoding="utf-8"))
    by_ref, live = {}, set()
    for f in sorted((ROOT / "dossier" / "records").rglob("*.json")):
        r = json.loads(f.read_text(encoding="utf-8"))
        for c in r["claims"]:
            ref = f"{r['record_id']}#{c['claim_id']}"
            by_ref[ref] = c
            if (c.get("review") or {}).get("status") not in ("superseded", "retracted"):
                live.add(ref)
    covered = {ref for kind, ref in ids.values() if kind == "real"}
    for n, ref in enumerate(sorted(live - covered), 1):
        ids[f"x{n:03d}"] = ("real", ref)
    return ids, key, by_ref, live


def main(cache, limit=None):
    cache = Path(cache)
    (OUT / "results").mkdir(parents=True, exist_ok=True)
    key_ = api_key()
    ids, planted, by_ref, live = items()
    (OUT / "items.json").write_text(json.dumps(ids, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    lock = threading.Lock()
    spent = [sum(cost(json.loads(f.read_text(encoding="utf-8")).get("usageMetadata", {}))
                 for f in (OUT / "results").glob("*.json"))]
    todo = [v for v in sorted(ids) if not (OUT / "results" / f"{v}.json").exists()]
    if limit:
        todo = todo[:limit]

    def run(vid):
        kind, ref = ids[vid]
        c = by_ref[ref]
        stmt = c["statement"] if kind == "real" else planted[ref]["mutated_statement"]
        contents = [{"role": "user", "parts": [{"text": prompt_text(cache, stmt, c)}]}]
        with lock:
            if spent[0] >= STOP_AT:
                return f"{vid}: not launched, spend {spent[0]:.2f} reached the stop line"
        try:
            n_in = with_backoff(post, key_, f"{MODEL}:countTokens", {"contents": contents})["totalTokens"]
            if n_in * PRICE_IN / 1e6 + 0.10 > ITEM_CAP:  # 0.10 = generous allowance for thinking + output
                return f"{vid}: skipped, input {n_in} tokens would exceed the ${ITEM_CAP} item cap"
            body = {"systemInstruction": {"parts": [{"text": VC.VERIFY_SYSTEM}]}, "contents": contents,
                    "generationConfig": {"responseMimeType": "application/json", "responseSchema": SCHEMA,
                                         "maxOutputTokens": MAX_OUT, "thinkingConfig": {"thinkingLevel": "high"}}}
            r = with_backoff(post, key_, f"{MODEL}:generateContent", body)
        except Exception as e:
            return f"{vid} ({kind} {ref}): {type(e).__name__}: {e}"
        u = r.get("usageMetadata", {})
        with lock:
            spent[0] += cost(u)
        cand = (r.get("candidates") or [{}])[0]
        rec = {"item": vid, "kind": kind, "usageMetadata": u, "modelVersion": r.get("modelVersion"),
               "finishReason": cand.get("finishReason"), "cost_usd": round(cost(u), 5)}
        try:
            text = "".join(p.get("text", "") for p in cand["content"]["parts"] if not p.get("thought"))
            d = json.loads(text)
            assert d["verdict"] in VC.VERDICT_SCHEMA["properties"]["verdict"]["enum"]
            rec.update(d)
        except Exception as e:  # deterministic: recorded, never retried
            rec["error"] = f"unparseable response: {type(e).__name__}: {e}"
        (OUT / "results" / f"{vid}.json").write_text(json.dumps(rec, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        return None if "error" not in rec else f"{vid}: {rec['error']}"

    with ThreadPoolExecutor(WORKERS) as ex:
        errs = [e for e in ex.map(run, todo) if e]
    for e in errs:
        print("unresolved", e, flush=True)
    done = [v for v in ids if (OUT / "results" / f"{v}.json").exists()
            and "error" not in json.loads((OUT / "results" / f"{v}.json").read_text(encoding="utf-8"))]
    total = sum(cost(json.loads(f.read_text(encoding="utf-8")).get("usageMetadata", {})) for f in (OUT / "results").glob("*.json"))
    print(f"done {len(done)}/{len(ids)}; spend ${total:.4f} (cap ${HARD_CAP})", flush=True)
    return 1 if len(done) < len(ids) else 0


if __name__ == "__main__":
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    lim = int(sys.argv[sys.argv.index("--limit") + 1]) if "--limit" in sys.argv else None
    if "--item-cap" in sys.argv:
        ITEM_CAP = float(sys.argv[sys.argv.index("--item-cap") + 1])
    sys.exit(main(sys.argv[1], lim))
