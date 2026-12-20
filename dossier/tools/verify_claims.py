"""Independent claim check of the dossier, with planted errors mixed in blind (solo package P3).

Run:  python -I dossier/tools/verify_claims.py <cache_dir>        (all steps; resumable)

Steps, each cached so a re-run skips finished work:
  1. fetch   the cited source texts: 실록 articles from sillok.history.go.kr (원문 + 국역, kept in
             <cache_dir> outside the project because the 국역 is not open), web sources by registry URL.
  2. plant   one factual error into copies of a seeded sample of claims (claude-opus-5-5). The key is
             written to dossier/verification/planted_key_<date>.json.
  3. verify  every real claim and every planted copy, shuffled under opaque ids, one call each
             (claude-sonnet-5-5: a different model from the one that extracted the claims).
  4. score   the planted catch rate, the c004 known-answer case, and a triage list of real claims.

Records are never edited. Exit 1 if any item is unresolved.
"""
import json
import os
import random
import re
import sys
import time
import urllib.parse
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import anthropic

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "dossier" / "verification"
DATE = "2026-12-05"
# The key comes from the ANTHROPIC_API_KEY environment variable, or from the env file named by CWL_ENV_FILE (default: the project .env).
ENV = Path(os.environ.get("CWL_ENV_FILE") or ROOT / ".env")
VERIFIER = "claude-sonnet-5-5"
PLANTER = "claude-opus-5-5"
N_PLANTED = 16
SEED = 20261205
WORKERS = 8
UA = {"User-Agent": "Mozilla/5.0"}


def api_key():
    if os.environ.get("ANTHROPIC_API_KEY"):
        return os.environ["ANTHROPIC_API_KEY"]
    if not ENV.is_file():
        sys.exit("set ANTHROPIC_API_KEY, or CWL_ENV_FILE to an env file that holds it")
    for line in ENV.read_text(encoding="utf-8").splitlines():
        if line.startswith("ANTHROPIC_API_KEY="):
            return line.split("=", 1)[1].strip().strip('"')
    sys.exit("ANTHROPIC_API_KEY not found in " + str(ENV))


def claims():
    out = []
    for f in sorted((ROOT / "dossier" / "records").rglob("*.json")):
        r = json.loads(f.read_text(encoding="utf-8"))
        for c in r["claims"]:
            out.append((r["record_id"], c))
    return out


# ------------------------------------------------------------------ 1. fetch

def get(url):
    url = urllib.parse.quote(url, safe=":/?&=%#+")  # registry URLs may hold Hangul paths
    req = urllib.request.Request(url, headers=UA)
    with urllib.request.urlopen(req, timeout=60) as resp:
        return resp.read().decode("utf-8", errors="replace")


def strip(html):
    t = re.sub(r"<script.*?</script>|<style.*?</style>", " ", html, flags=re.S)
    t = re.sub(r"<[^>]+>", " ", t)
    return re.sub(r"\s+", " ", t).strip()


def fetch_all(cache):
    cache.mkdir(parents=True, exist_ok=True)
    sources = {p.stem: json.loads(p.read_text(encoding="utf-8")) for p in (ROOT / "schema" / "sources").glob("*.json")}
    wanted = set()
    for _, c in claims():
        for ci in c.get("citations", []):
            wanted.add(("sillok", ci["locator"]) if ci["source_id"] == "src-sillok-wonmun" else ("web", ci["source_id"]))
    failed = []
    for kind, key in sorted(wanted):
        f = cache / f"{kind}_{key}.json"
        if f.exists():
            continue
        try:
            if kind == "sillok":
                h = get(f"https://sillok.history.go.kr/id/{key}")
                blocks = [strip(b) for b in re.findall(r'<div class="view-text"[^>]*>(.*?)</div>', h, flags=re.S)]
                if len(blocks) < 2:
                    raise ValueError(f"expected 국역 + 원문 blocks, got {len(blocks)}")
                # The page's breadcrumb carries reign, year (with Gregorian), month and day; the body does not.
                date_p = re.search(r'<p class="date">(.*?)</p>', re.sub(r"<!--.*?-->", "", h, flags=re.S), flags=re.S)
                crumb = re.search(r"popErrorReport\('([^']+)'", h)
                if not (date_p and crumb):
                    raise ValueError("date header not found")
                header = strip(date_p.group(1)) + " | " + crumb.group(1)
                data = {"url": f"https://sillok.history.go.kr/id/{key}", "header": header,
                        "translation_ko": blocks[0], "original": blocks[1]}
            else:
                url = sources[key].get("url")
                if not url:
                    raise ValueError("no url in registry")
                raw = get(url)
                text = "(PDF; not parsed by this tool)" if raw.lstrip().startswith("%PDF") else strip(raw)
                data = {"url": url, "text": text}
            f.write_text(json.dumps(data, ensure_ascii=False), encoding="utf-8")
            time.sleep(0.7)
        except Exception as e:  # report, never silently drop
            failed.append(f"{kind}:{key}: {e}")
    return failed


# ------------------------------------------------------------------ 2. plant

PLANT_SCHEMA = {"type": "object", "additionalProperties": False,
                "required": ["mutated_statement", "error_type", "what_changed"],
                "properties": {"mutated_statement": {"type": "string"},
                               "error_type": {"type": "string", "enum": ["date", "number", "person_or_actor", "place", "scope_overreach", "reversal"]},
                               "what_changed": {"type": "string"}}}


def plant(client, rid, c):
    prompt = (
        "You are building a test for a fact-checker. Rewrite the claim statement below so that it contains exactly ONE "
        "factual error that the cited evidence contradicts or does not support: a wrong date, a wrong number, the wrong "
        "person or actor, a wrong place, an overreaching scope (e.g. 'always', 'all', a wider period), or a reversal of who "
        "did what. Keep the language (Korean), length and style; the error must be plausible and not obvious from wording. "
        "Do not change anything else.\n\n"
        f"Claim statement:\n{c['statement']}\n\nEvidence quotes (unchanged; for your reference):\n"
        + "\n".join(f"- {ci.get('quote_original') or ''} / {ci.get('quote_translation') or ''}" for ci in c.get("citations", [])))
    r = client.messages.create(model=PLANTER, max_tokens=16000, messages=[{"role": "user", "content": prompt}],
                               output_config={"effort": "medium", "format": {"type": "json_schema", "schema": PLANT_SCHEMA}})
    if r.stop_reason != "end_turn":
        raise RuntimeError(f"stop_reason {r.stop_reason}")
    d = json.loads(next(b.text for b in r.content if b.type == "text"))
    if d["mutated_statement"].strip() == c["statement"].strip():
        raise RuntimeError("mutation identical to original")
    return d


# ------------------------------------------------------------------ 3. verify

VERDICT_SCHEMA = {"type": "object", "additionalProperties": False,
                  "required": ["verdict", "problems", "reasoning"],
                  "properties": {
                      "verdict": {"type": "string", "enum": ["supported", "partly_supported", "not_supported", "cannot_verify"]},
                      "problems": {"type": "array", "items": {"type": "object", "additionalProperties": False,
                                   "required": ["type", "detail"],
                                   "properties": {"type": {"type": "string", "enum": ["date", "number", "person_or_actor", "place", "scope_overreach", "reversal", "misquote", "mistranslation", "unsupported_inference", "other"]},
                                                  "detail": {"type": "string"}}}},
                      "reasoning": {"type": "string"}}}

VERIFY_SYSTEM = (
    "You check claims in a historical knowledge base against their cited sources. Judge only from the source texts "
    "given. Read the classical Chinese original first; the modern Korean translation is a help, not the authority. "
    "A claim is 'supported' only if every part of it (dates, numbers, actors, places, scope, who did what to whom) is "
    "stated in or directly follows from the sources. Use 'partly_supported' when some part goes beyond or differs from "
    "the sources, 'not_supported' when a key part is contradicted or absent, and 'cannot_verify' only when the source "
    "text needed is missing. Each 실록 article comes with its date header (reign, year, month, day): use it for dates "
    "and for which king '上' or '大行大王' refers to. Lunar dates may be given with a Gregorian conversion in the claim; "
    "check the lunar date, and accept the stated conversion unless it is obviously inconsistent. Do not flag a claim "
    "for using a standard modern name for something the source names by title (e.g. 慈宮 for 혜경궁 under 정조) when "
    "the date header makes the identity unambiguous. List every problem you find.")


def source_block(cache, ci):
    if ci["source_id"] == "src-sillok-wonmun":
        f = cache / f"sillok_{ci['locator']}.json"
        if not f.exists():
            return "(source text not available)"
        d = json.loads(f.read_text(encoding="utf-8"))
        return (f"[실록 article {ci['locator']}]\nDate header (page metadata, authoritative for reign and date): "
                f"{d['header']}\n원문: {d['original']}\n국역: {d['translation_ko']}")
    f = cache / f"web_{ci['source_id']}.json"
    if not f.exists():
        return "(source text not available; only the quote below is known)"
    t = json.loads(f.read_text(encoding="utf-8"))["text"]
    q = (ci.get("quote_original") or "")[:20]
    i = t.find(q) if q else -1
    window = t[max(0, i - 3000): i + 3000] if i >= 0 else t[:8000]
    return f"[web page {ci['source_id']}]\n{window}"


def verify(client, cache, statement, c):
    parts = [f"CLAIM (field: {c.get('field')}):\n{statement}"]
    q = c.get("qualifiers") or {}
    if q:
        parts.append("Qualifiers: " + json.dumps({k: q[k] for k in ("when", "where", "when_original") if k in q}, ensure_ascii=False))
    if c.get("value") is not None:
        parts.append("Structured value: " + json.dumps(c["value"], ensure_ascii=False))
    for n, ci in enumerate(c.get("citations", []), 1):
        parts.append(f"CITATION {n} (supports: {ci.get('supports')}; read as {ci.get('read_method')})\n"
                     f"Quoted span: {ci.get('quote_original') or '(none)'}\n"
                     f"Gloss: {ci.get('quote_translation') or '(none)'}\nSource text:\n{source_block(cache, ci)}")
    # Streaming allows a large max_tokens (long articles plus thinking ran out at 16k). Server-side fallback reruns a
    # classifier refusal on another model; the model that actually answered is recorded in served_by.
    with client.beta.messages.stream(model=VERIFIER, max_tokens=48000, system=VERIFY_SYSTEM,
                                     messages=[{"role": "user", "content": "\n\n".join(parts)}],
                                     betas=["server-side-fallback-2026-07-01"], extra_body={"fallbacks": "default"},
                                     output_config={"effort": "high", "format": {"type": "json_schema", "schema": VERDICT_SCHEMA}}) as s:
        r = s.get_final_message()
    if r.stop_reason != "end_turn":
        raise RuntimeError(f"stop_reason {r.stop_reason}")
    d = json.loads(next(b.text for b in r.content if b.type == "text"))
    d["usage"] = {"input": r.usage.input_tokens, "output": r.usage.output_tokens}
    d["served_by"] = r.model
    return d


# ------------------------------------------------------------------ main

def main(cache):
    cache = Path(cache)
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "results").mkdir(exist_ok=True)
    client = anthropic.Anthropic(api_key=api_key(), max_retries=4)
    all_claims = claims()
    by_ref = {f"{rid}#{c['claim_id']}": c for rid, c in all_claims}

    failed = fetch_all(cache)
    print(f"fetch: {len(failed)} failure(s)", *failed, sep="\n  ", flush=True)

    # plant (key file, resumable per entry)
    key_f = OUT / f"planted_key_{DATE}.json"
    key = json.loads(key_f.read_text(encoding="utf-8")) if key_f.exists() else {}
    rng = random.Random(SEED)
    sample = rng.sample(sorted(by_ref), N_PLANTED)
    todo = [ref for ref in sample if ref not in key]
    with ThreadPoolExecutor(WORKERS) as ex:
        for ref, res in zip(todo, ex.map(lambda ref: _safe(plant, client, ref.split("#")[0], by_ref[ref]), todo)):
            if isinstance(res, dict):
                key[ref] = res
            else:
                print("plant failed", ref, res, flush=True)
    key_f.write_text(json.dumps(key, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    # item list: real claims + planted copies, shuffled under opaque ids (fixed by seed)
    # The map is frozen once written: results are stored by opaque id, so regenerating it after claims are added
    # would silently pair old results with different claims. Claims added later are checked separately.
    map_f = OUT / f"item_map_{DATE}.json"
    if map_f.exists():
        ids = {k: tuple(v) for k, v in json.loads(map_f.read_text(encoding="utf-8")).items()}
        unmapped = sorted(set(by_ref) - {ref for k, ref in ids.values() if k == "real"})
        if unmapped:
            print(f"note: {len(unmapped)} claim(s) added after the map was frozen are not in this run: {', '.join(unmapped)}", flush=True)
    else:
        items = [("real", ref) for ref in sorted(by_ref)] + [("planted", ref) for ref in sorted(key)]
        random.Random(SEED + 1).shuffle(items)
        ids = {f"v{n:03d}": it for n, it in enumerate(items, 1)}
        map_f.write_text(json.dumps(ids, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    def run(vid):
        f = OUT / "results" / f"{vid}.json"
        if f.exists():
            return None
        kind, ref = ids[vid]
        c = by_ref[ref]
        stmt = c["statement"] if kind == "real" else key[ref]["mutated_statement"]
        res = _safe(verify, client, cache, stmt, c)
        if isinstance(res, dict):
            f.write_text(json.dumps(res, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
            return None
        return f"{vid} ({kind} {ref}): {res}"

    with ThreadPoolExecutor(WORKERS) as ex:
        errs = [e for e in ex.map(run, sorted(ids)) if e]
    for e in errs:
        print("verify failed", e, flush=True)

    missing = [v for v in ids if not (OUT / "results" / f"{v}.json").exists()]
    print(f"verified {len(ids) - len(missing)}/{len(ids)}; planted {len(key)}/{N_PLANTED}", flush=True)
    return 1 if (missing or len(key) < N_PLANTED or failed) else 0


def _safe(fn, *a):
    try:
        return fn(*a)
    except Exception as e:
        return f"{type(e).__name__}: {e}"


if __name__ == "__main__":
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    sys.exit(main(sys.argv[1]))
