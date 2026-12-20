"""Draft corrections for three claims the 2026-12-10 Gemini cross-family check flagged (owner: "Do all three", 2026-12-10).

Run:  python -B -I dossier/tools/apply_gemini_flag_corrections_2026-12-10.py check <cache_dir>   gemini-4-neon checks each draft
      python -B -I dossier/tools/apply_gemini_flag_corrections_2026-12-10.py apply <cache_dir>   write them (owner's go-ahead only)

The three flags, each confirmed against the 원문 and the 국역 in the cache before drafting:
  cwl-con-cheonse-manse#c014     the 국역 reads 備局堂上 as the last of those summoned and 諸大臣 as the ones who stepped forward;
                                 '古有殿上, 皆呼萬歲' is a cited precedent ('예전에도 … 부른 일이 있었다'), not a general rule.
  cwl-evt-bongsudang-jinchan#c002 the seat was set 前一日, the day before the 윤2월 13일 banquet, so the day-level date was off by one.
  cwl-evt-hwaseong-seongyeok#c005 匠手 are skilled artisans (국역 '장수(匠手)들'); '장인과 일꾼들' added labourers.

Each correction is a NEW claim with `supersedes`; the old claim is marked superseded, never edited in place. Record-level
references move to the new claim. Every quote is re-found (whitespace-insensitive) in the cached source text; a miss aborts.
The drafter is claude-opus-5-5 (Anthropic); the checker is gemini-4-neon (Google), a different model family, using the same
prompt and verdict schema as dossier/tools/verify_claims_gemini.py. `apply` refuses unless every check says 'supported'.
Idempotent. Nothing here sets human_reviewed: that is the owner's, through apply_owner_review.py.
"""
import copy
import importlib.util
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
RECORDS = ROOT / "dossier" / "records"
OUT = ROOT / "dossier" / "verification" / "gemini_flag_corrections_2026-12-10"
_spec = importlib.util.spec_from_file_location("vcg", Path(__file__).with_name("verify_claims_gemini.py"))
G = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(G)
RUN = "20261210-gemini-flag-corrections"
CHECK_RUN = "20261210-gemini-flag-check"
DAY = "2026-12-10"
NOW = "2026-12-10T15:00:00+09:00"
GEN = {"model": "claude-opus-5-5", "provider": "Anthropic", "date": DAY}
C, B, H = "concept/cwl-con-cheonse-manse.json", "event/cwl-evt-bongsudang-jinchan.json", "event/cwl-evt-hwaseong-seongyeok.json"


def sillok(locator, quote, gloss):
    return {"source_id": "src-sillok-wonmun", "locator": locator, "locator_type": "sillok_article_id",
            "quote_original": quote, "quote_rights": {"content_layer": "original_text", "excerpt_chars": len(quote)},
            "read_method": "full_text", "supports": "supports", "accessed": DAY, "quote_translation": gloss, "translation_by": "agent"}


# (record, old id, new id, statement, citations, qualifier changes, reasoning or None to keep, reason)
CORRECTIONS = [
    (C, "c014", "c015",
     "1774년 1월 2일(영조 50), 영조가 집경당에서 봉조하, 시임·원임 대신, 기사 당상, 비국 당상을 소견했을 때 여러 대신(諸大臣)이 앞에 나와 千歲를 "
     "부르고 모든 신하가 따라 불렀다. 영조가 '殿上에서 어찌 呼嵩의 일이 있는가'라고 묻자, 대신들은 예전에도 전상에서 모두 萬歲를 부른 일이 있었다"
     "(古有殿上, 皆呼萬歲)고 대답했다. 기사는 그 '예전'이 중국인지 조선인지 밝히지 않는다.",
     lambda: [sillok("wua_15001002_002", "召見奉朝賀、時ㆍ原任大臣、耆社堂上。 備堂諸大臣進前呼千歲, 諸臣皆呼千歲。",
                     "봉조하, 시임·원임 대신, 기사 당상, 비국 당상을 소견하니 여러 대신이 앞에 나아가 천세를 부르고 여러 신하가 모두 천세를 부르다 "
                     "(DB 표점은 備堂 앞에 마침표를 두지만 국역은 備堂을 소견 대상으로 읽는다)"),
              sillok("wua_15001002_002", "上曰: \"殿上豈有呼嵩之事?\" 大臣以古有殿上, 皆呼萬歲仰對。",
                     "임금이 '전상에서 어찌 호숭하는 일이 있는가' 하니 대신들이 예전에도 전상에서 모두 만세를 부른 일이 있었다고 대답하다")],
     {},
     "Interpretation, not in the sources: the ministers defended their own 千歲 by citing an earlier instance of 萬歲 in the hall. The database "
     "punctuation puts a full stop before 備堂, which would make '備堂諸大臣' the subject; the NIKH 국역 instead reads 備局堂上 as the last of those "
     "summoned and 諸大臣 as those who stepped forward, and this claim follows the 국역's reading. '呼嵩' is glossed as shouting 萬歲 by the 국역 "
     "editors' footnote, not by the 실록 text. Nothing in the article says the precedent is Chinese, and one exchange does not show what "
     "18th-century ministers generally understood.",
     "Gemini (2026-12-10) flagged that c014 named '備堂 대신들' as the ones who called 千歲, following the database punctuation, and rendered "
     "'古有殿上, 皆呼萬歲' as a general rule. Both points confirmed against the 국역; the new claim follows it and states the precedent as one."),
    (B, "c002", "c010",
     "윤2월 13일 봉수당 진찬의 하루 전(前一日), 곧 윤2월 12일에 상침(尙寢)이 소속 인원을 거느리고 행궁 내전 북벽에 남향으로 혜경궁의 자리를 설치했다.",
     None,
     {"when": "1795", "when_original": None},
     "The 실록 article is dated 윤2월 13일 (乙未), the day of the banquet; the seating was set up 前一日, the day before. The day-level date of the "
     "act (윤2월 12일) is stated in the text only; its KASI conversion has not been run, so the structured date is kept at year precision.",
     "Gemini (2026-12-10) flagged that c002 carried the 윤2월 13일 article date while the act happened 前一日. Confirmed against the 원문 and 국역 "
     "('하루 전에'); the new claim names the day in its text and drops the off-by-one day-level date."),
    (H, "c005", "c016",
     "1796년 8월 18일 화성 성역의 장수(匠手), 곧 기술을 가진 장인들에게 음식을 내려 위로하고 승지를 보내 노고를 물었다.",
     lambda: [sillok("wva_12008018_001", "○庚寅/犒饋華城役匠手, 遣承旨勞問。", "화성 성역의 장수(匠手)들에게 호궤하고 승지를 보내어 위문하다")],
     {},
     None,
     "Gemini (2026-12-10) flagged that c005 rendered 匠手 as '장인과 일꾼들', adding labourers the text does not name. Confirmed against the 국역 "
     "('장수(匠手)들'); the new claim keeps to skilled artisans."),
]
REF_FIELDS = [("summary", "based_on_claims"), ("conflicts", "claim_ids"), ("common_misconceptions", "corrected_by_claims"),
              ("worldbuilding", "based_on_claims")]
SUMMARY_REPLACE = {H: ("1796년 8월 일꾼 위로(c005)", "1796년 8월 장수(匠手) 호궤(c016)")}
VERIFICATION = {"verifier_type": "agent", "verified_on": DAY, "run_id": CHECK_RUN,
                "independent_of": {"extraction_run_id": RUN, "used_different_source": False,
                                   "note": "Each quote was re-found (whitespace-insensitive) in the cached 실록 text by "
                                           "dossier/tools/apply_gemini_flag_corrections_2026-12-10.py, and the claim was checked against the "
                                           "source by gemini-4-neon (Google), a different model family from the drafter claude-opus-5-5 "
                                           "(dossier/verification/gemini_flag_corrections_2026-12-10/)."}}


def norm(s):
    return re.sub(r"\s", "", s)


def load(rec):
    return json.loads((RECORDS / rec).read_text(encoding="utf-8"))


def build_claims():
    out = []
    for rec, old_id, new_id, stmt, cites, qchange, reasoning, reason in CORRECTIONS:
        old = next(c for c in load(rec)["claims"] if c["claim_id"] == old_id)
        q = copy.deepcopy(old.get("qualifiers", {}))
        for k, v in qchange.items():
            if v is None:
                q.pop(k, None)
            else:
                q[k] = v
        new = {"claim_id": new_id, "field": old["field"], "statement": stmt, "statement_lang": "ko",
               "status": old.get("status", "fact"), "evidence_grade": old["evidence_grade"], "confidence": "medium", "rank": "normal",
               "citations": cites() if cites else [dict(ci, accessed=DAY) for ci in copy.deepcopy(old["citations"])],
               "verification": copy.deepcopy(VERIFICATION),
               "provenance": {"agent_role": "extraction", "agent_type": "software", "generated_by": GEN, "run_id": RUN, "created_at": NOW},
               "review": {"status": "draft", "notes": f"Supersedes {old_id}. Awaiting owner review."},
               "qualifiers": q}
        if old.get("value") is not None:
            new["value"] = copy.deepcopy(old["value"])
        if reasoning or old.get("reasoning"):
            new["reasoning"] = reasoning or old["reasoning"]
        new["supersedes"] = {"claim_ref": old_id, "reason": reason, "actor": RUN, "date": DAY}
        out.append((rec, old_id, new))
    return out


def quotes_found(cache, new):
    miss = []
    for ci in new["citations"]:
        f = cache / f"sillok_{ci['locator']}.json"
        if not f.exists() or norm(ci["quote_original"]) not in norm(json.loads(f.read_text(encoding="utf-8"))["original"]):
            miss.append(f"{f.name}: {ci['quote_original'][:60]}")
    return miss


def check(cache):
    OUT.mkdir(parents=True, exist_ok=True)
    key, bad = G.api_key(), 0
    for rec, _, new in build_claims():
        ref = f"{Path(rec).stem}#{new['claim_id']}"
        f = OUT / f"{ref.replace('#', '_')}.json"
        if f.exists():
            continue
        miss = quotes_found(cache, new)
        if miss:
            print("QUOTE MISS", ref, miss)
            bad += 1
            continue
        contents = [{"role": "user", "parts": [{"text": G.prompt_text(cache, new["statement"], new)}]}]
        body = {"systemInstruction": {"parts": [{"text": G.VC.VERIFY_SYSTEM}]}, "contents": contents,
                "generationConfig": {"responseMimeType": "application/json", "responseSchema": G.SCHEMA,
                                     "maxOutputTokens": G.MAX_OUT, "thinkingConfig": {"thinkingLevel": "high"}}}
        r = G.with_backoff(G.post, key, f"{G.MODEL}:generateContent", body)
        cand = r["candidates"][0]
        d = json.loads("".join(p.get("text", "") for p in cand["content"]["parts"] if not p.get("thought")))
        u = r.get("usageMetadata", {})
        f.write_text(json.dumps({"ref": ref, "statement": new["statement"], "model": r.get("modelVersion"), "usageMetadata": u,
                                 "cost_usd": round(G.cost(u), 5), **d}, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        print(ref, d["verdict"], [p["type"] for p in d["problems"]], f"${G.cost(u):.3f}", flush=True)
    return bad


def apply(cache):
    v = {}
    for rec, _, new in build_claims():
        f = OUT / f"{Path(rec).stem}_{new['claim_id']}.json"
        v[f"{Path(rec).stem}#{new['claim_id']}"] = json.loads(f.read_text(encoding="utf-8")) if f.exists() else None
    not_ok = {k: (d["verdict"] if d else "no check file") for k, d in v.items() if not d or d["verdict"] != "supported"}
    if not_ok:
        sys.exit(f"ABORT: every new claim must be 'supported' by the independent check first: {not_ok}")
    recs = {}
    for rec, old_id, new in build_claims():
        r = recs.setdefault(rec, load(rec))
        ids = {c["claim_id"]: c for c in r["claims"]}
        if new["claim_id"] in ids:
            print("skip (exists)", rec, new["claim_id"])
            continue
        if quotes_found(cache, new):
            sys.exit(f"ABORT quote not found in {new['claim_id']}")
        new["verification"]["independent_of"]["note"] += " Verdict: supported."
        old = ids[old_id]
        old["review"] = {"status": "superseded", "notes": f"Superseded by {new['claim_id']} on {DAY}. {old['review'].get('notes', '')}".strip()}
        r["claims"].append(new)
        for top, key in REF_FIELDS:
            nodes = r.get(top, [])
            for node in (nodes if isinstance(nodes, list) else [nodes]):
                if key in node:
                    node[key] = [new["claim_id"] if x == old_id else x for x in node[key]]
        print("added", rec, new["claim_id"], "supersedes", old_id)
    for rec, (a, b) in SUMMARY_REPLACE.items():
        if rec in recs and a in recs[rec]["summary"]["text"]:
            recs[rec]["summary"]["text"] = recs[rec]["summary"]["text"].replace(a, b)
    for rec, r in recs.items():
        (RECORDS / rec).write_text(json.dumps(r, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    mode, cache = sys.argv[1], Path(sys.argv[2])
    if mode == "check":
        sys.exit(1 if check(cache) else 0)
    if mode == "apply":
        apply(cache)
