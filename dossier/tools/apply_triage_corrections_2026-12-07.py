"""Draft corrections for the claims the 2026-12-05 independent check flagged (owner approved the run on 2026-12-07).

Run:  python -B -I dossier/tools/apply_triage_corrections_2026-12-07.py fetch <cache_dir>   source texts into the cache
      python -B -I dossier/tools/apply_triage_corrections_2026-12-07.py check <cache_dir>   claude-opus-5-5 checks each new claim
      python -B -I dossier/tools/apply_triage_corrections_2026-12-07.py apply <cache_dir>   write the claims (needs every check 'supported')

Each correction is a NEW draft claim with `supersedes`; the old claim is marked superseded, never edited in place.
Record-level references (summary, conflicts, misconceptions, worldbuilding) move to the new claim. Every quote is re-found,
whitespace-insensitively, in the source text fetched from the source before anything is written; a miss aborts.
The drafting model (claude-sonnet-5-5) differs from the checking model (claude-opus-5-5), so the check is not a self-check.
Idempotent: a correction whose new claim already exists is skipped. Nothing here is human-reviewed.
"""
import copy
import html
import importlib.util
import json
import re
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
_spec = importlib.util.spec_from_file_location("verify_claims", Path(__file__).with_name("verify_claims.py"))
VC = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(VC)
VC.VERIFIER = "claude-opus-5-5"  # the drafter is claude-sonnet-5-5: the checker must be another model
OUT = ROOT / "dossier" / "verification" / "triage_corrections_2026-12-07"
RUN = "20261207-triage-corrections"
CHECK_RUN = "20261207-opus-check"
NOW = "2026-12-07T12:00:00+09:00"
DAY = "2026-12-07"
GEN = {"model": "claude-sonnet-5-5", "provider": "Anthropic", "date": DAY}
RECORDS = ROOT / "dossier" / "records"


def norm(s):
    return re.sub(r"\s", "", s)


def sillok(locator, quote, gloss):
    return {"source_id": "src-sillok-wonmun", "locator": locator, "locator_type": "sillok_article_id",
            "quote_original": quote, "quote_rights": {"content_layer": "original_text", "excerpt_chars": len(quote)},
            "read_method": "full_text", "supports": "supports", "accessed": DAY,
            "quote_translation": gloss, "translation_by": "agent"}


def reuse(rec, old_id, gloss_override=None):
    """The old claim's citations, re-dated; glosses may be overridden per locator."""
    r = json.loads((RECORDS / rec).read_text(encoding="utf-8"))
    old = next(c for c in r["claims"] if c["claim_id"] == old_id)
    out = []
    for ci in old["citations"]:
        n = copy.deepcopy(ci)
        n["accessed"] = DAY
        if gloss_override and ci["locator"] in gloss_override:
            n["quote_translation"] = gloss_override[ci["locator"]]
        out.append(n)
    return out


H = "concept/cwl-con-hung-seungha.json"
C = "concept/cwl-con-cheonse-manse.json"
G = "concept/cwl-con-geojunggi.json"

# (record, old id, new id, field, statement, citations, qualifiers.when, reasoning or None, reason)
CORRECTIONS = [
    (H, "c001", "c010", "practice",
     "세종(1450)부터 명종(1567)까지, 재위 중 죽은 일곱 왕의 사망 기사는 서술에서 '上薨'으로 적혔다: 세종·문종·예종·성종·중종·인종·명종(왕마다 "
     "기사 1건씩 확인). 이 일곱 건 밖의 왕과 기사는 이 주장에서 확인하지 않았다.",
     lambda: reuse(H, "c001"), "1450/1567", None,
     "c001 stated the range as 1450–1608 and said 'every king who died in office', but cites no 선조 article and shows one "
     "article for each of seven kings. The new claim states the seven kings and stops at 명종; 선조 is covered by c012 "
     "(independent check, dossier/verification/triage_2026-12-05.md)."),
    (H, "c003", "c011", "practice",
     "효종(1659)부터 철종(1863)까지 아홉 왕 전원의 사망 기사에 '昇遐'가 쓰였다: 효종·현종·숙종·경종·영조·정조·순조·헌종·철종(왕마다 사망을 "
     "기록한 기사 1건씩 확인). 같은 기사 안의 다른 표현이나 졸기·애책문 등 다른 기사는 이 주장에서 확인하지 않았다.",
     lambda: reuse(H, "c003"), "1659/1863", None,
     "c003 said the death article of every king 효종–철종 was 'written' 昇遐, which reads as a general rule of the 사관. "
     "The nine articles show 昇遐 in one death article per king. The new claim says that and stops there (independent check)."),
    (H, "c004", "c012", "change_event",
     "1608–1649년의 두 사례에서, 같은 왕의 죽음이 어느 실록에 실렸느냐에 따라 '昇遐(升遐)'와 '薨'이 갈렸다. 선조(1608)는 『선조실록』에서 "
     "동궁이 인용한 내전 하교에 '昇遐'가 쓰이고, 『광해군일기』[중초본]의 서술 기사는 '上薨'이다. 인조(1649)는 『인조실록』에서 '上升遐', "
     "『효종실록』에서 '仁祖大王薨'이다.",
     lambda: reuse(H, "c004", {
         "wna_14102001_019": "동궁이 '내전의 하교'를 인용하여 '즉각 임금께서 정침에서 승하하셨다'고 대신에게 하령하다 (『선조실록』)",
         "woa_10002001_015": "곡소리가 안에서 밖으로 들리더니 '上薨' (『광해군일기』[중초본] 광해 즉위년 2월 1일, 선조의 죽음)",
         "wpa_12705008_001": "'上升遐于昌德宮之大造殿東寢' (『인조실록』)",
         "wqa_10005008_001": "'仁祖大王薨于昌德宮之正殿' (『효종실록』 즉위년 5월 8일)"}),
     "1608/1649",
     "c004 framed the pair as a '전환기 1608–1659' and attributed the 선조 上薨 to the 선조 entry. The 上薨 is in the 광해군일기"
     "[중초본] (id prefix woa), a different compilation from the 선조실록 (wna). The evidence is two deaths in which the term "
     "depends on the 실록 consulted. The 'transition period' is an interpretation and its end year is not fixed by this "
     "evidence (the 1659 date belongs to c011).",
     "c004 gave a transition period of 1608–1659 that its sources do not fix (nothing cited is dated 1659), and did not "
     "say that the 선조 上薨 is from the 광해군일기. The check also noted that the 'transition' framing is not in the sources "
     "(independent check)."),
    (H, "c006", "c013", "terminology",
     "1469년 11월 28일(예종 1년) 예종이 죽은 날, 『예종실록』의 서술 기사는 '上薨'이라 쓰고(진시에 자미당에서), 같은 날의 다른 기사는 즉위와 "
     "'昇遐'를 종묘·영녕전·영창전·사직에 고했다고 기록한다(告卽位及昇遐). 두 말이 같은 날 같은 실록에 함께 나온다.",
     lambda: [sillok("wha_10111028_004", "辰時, 上薨于紫薇堂。", "진시에 임금이 자미당에서 훙하다"),
              sillok("wha_10111028_010", "告卽位及昇遐于宗廟、永寧殿、永昌殿、社稷。",
                     "즉위와 승하를 종묘·영녕전·영창전·사직에 고하다 (기사 제목: 임금이 즉위하고 대행 대왕이 승하한 것을 고하다)")],
     "1469",
     "Interpretation, not in the sources: the 사관's narrative formula and the rite's vocabulary differed in 1469, so 昇遐 was "
     "not new in 1659. One day in one 실록 does not show whether the rite used 昇遐 in every period; the original c006 "
     "generalised to 1392–1863 from this one article.",
     "c006 cited only the rite article, which does not say who died that day, and generalised to all periods from one example. "
     "The same date's death article (wha_10111028_004) shows 예종's 上薨, so the new claim cites both and keeps the scope to "
     "that day (independent check: the claim is true but the cited source alone did not show it)."),
    (C, "c008", "c014", "historiography",
     "1774년 1월 2일(영조 50), 집경당에서 備堂 대신들이 앞에 나와 千歲를 부르고 모든 신하가 따라 부르자, 영조는 '殿上에서 어찌 呼嵩의 일이 "
     "있는가'라고 물었다. 대신들은 '옛날에는 전상에서 모두 萬歲를 불렀다(古有殿上, 皆呼萬歲)'고 대답했다. 기사는 '옛날'이 중국인지 조선인지 밝히지 않는다.",
     lambda: [sillok("wua_15001002_002", "備堂諸大臣進前呼千歲, 諸臣皆呼千歲。", "비당 제대신이 앞에 나아가 천세를 부르니 여러 신하가 모두 천세를 부르다"),
              sillok("wua_15001002_002", '上曰: "殿上豈有呼嵩之事?" 大臣以古有殿上, 皆呼萬歲仰對。',
                     "임금이 '전상에서 어찌 호숭하는 일이 있는가' 하니 대신들이 '옛날에는 전상에서 모두 만세를 불렀다'고 대답하다")],
     "1774",
     "Interpretation, not in the sources: the ministers defended their own 千歲 by an older precedent of 萬歲 in the hall. "
     "'呼嵩' (嵩呼) is glossed as shouting 萬歲 by the 국역 editors' footnote, not by the 실록 text. Nothing in the article says "
     "the 古 is Chinese, and one exchange does not show what 18th-century ministers generally understood.",
     "c008's last sentence ('18세기 신하들도 萬歲를 중국 고사로 인식') is not in the source and generalises one exchange; the "
     "source also opens with the ministers shouting 千歲, which c008 left out (independent check)."),
    (G, "c002", "c005", "relation",
     None, None, "1776/1800", None,
     "c002's qualifier gave 1794/1796, but the cited EncyKorea entry says only 'during 정조's reign' (정조 때). The new claim "
     "keeps the statement and the citation and states the period the source gives (independent check)."),
]

REF_FIELDS = [("summary", "based_on_claims"), ("conflicts", "claim_ids"), ("common_misconceptions", "corrected_by_claims"),
              ("worldbuilding", "based_on_claims")]
SUMMARY_TEXT = {
    H: "실록의 왕 사망 기사는 시기에 따라 말이 다르다. 세종부터 명종까지 확인한 일곱 왕은 '上薨'(c010), 상왕·태상왕도 薨(c002); 효종부터 "
       "철종까지 아홉 왕은 모두 '昇遐'(c011). 선조(1608)와 인조(1649)는 어느 실록이냐에 따라 薨과 昇遐가 갈리고(c012), 편찬본에 따라 다르기도 "
       "하다(c005). 昇遐라는 말은 1469년에도 쓰였다(c013).",
    G: "도르래로 무거운 물체를 드는 기구로, 정조 때 수원성곽을 쌓는 데 쓰였고 정약용의 『기중도설』에 그림이 있다(c001, c005). 서양 기계서의 영향은 "
       "추정이다(c003). 실록에는 이름이 나오지 않는다(c004).",
}
MISCONCEPTION_WHY = {
    (H, "m001"): "The 실록 writes 上薨 in the death entries of the seven kings checked from 세종 to 명종 (c010) and in the 광해군일기 entry for "
                 "선조 (c012); 昇遐 is the word in the death entries of all nine kings from 효종 to 철종 (c011).",
}

VERIFICATION = {"verifier_type": "agent", "verified_on": DAY, "run_id": CHECK_RUN,
                "independent_of": {"extraction_run_id": RUN, "used_different_source": False,
                                   "note": "Each quote was re-found (whitespace-insensitive) in the page text fetched from its source by "
                                           "dossier/tools/apply_triage_corrections_2026-12-07.py, and the claim was checked against the "
                                           "source by claude-opus-5-5 (dossier/verification/triage_corrections_2026-12-07/). The drafter "
                                           "was claude-sonnet-5-5, a different model, but the same family: errors both would make the same way can pass."}}


def build_claims():
    """Resolve each correction into a full dict (without writing anything)."""
    out = []
    for rec, old_id, new_id, field, stmt, cites, when, reasoning, reason in CORRECTIONS:
        r = json.loads((RECORDS / rec).read_text(encoding="utf-8"))
        old = next(c for c in r["claims"] if c["claim_id"] == old_id)
        citations = cites() if cites else [dict(ci, accessed=DAY) for ci in copy.deepcopy(old["citations"])]
        new = {"claim_id": new_id, "field": field or old["field"], "statement": stmt or old["statement"], "statement_lang": "ko",
               "status": old.get("status", "fact"), "evidence_grade": old["evidence_grade"], "confidence": "medium", "rank": "normal",
               "citations": citations, "verification": copy.deepcopy(VERIFICATION),
               "provenance": {"agent_role": "extraction", "agent_type": "software", "generated_by": GEN, "run_id": RUN, "created_at": NOW},
               "review": {"status": "draft", "notes": f"Supersedes {old_id}. {reason} Awaiting owner review."},
               "qualifiers": dict(copy.deepcopy(old.get("qualifiers", {})), when=when)}
        if reasoning:
            new["reasoning"] = reasoning
        elif old.get("reasoning"):  # the old claim's reasoning still applies when only a qualifier or citation changes
            new["reasoning"] = old["reasoning"]
        new["supersedes"] = {"claim_ref": old_id, "reason": reason, "actor": RUN, "date": DAY}
        out.append((rec, old_id, new))
    return out


def source_text(cache, ci):
    if ci["source_id"] == "src-sillok-wonmun":
        return json.loads((cache / f"sillok_{ci['locator']}.json").read_text(encoding="utf-8"))["original"]
    return json.loads((cache / f"web_{ci['source_id']}.json").read_text(encoding="utf-8"))["text"]


def get(url):  # transient disconnects happen on sillok.history.go.kr; retry those only
    last = None
    for i in range(4):
        try:
            return VC.get(url)
        except Exception as e:  # network error: plausible transient mechanism
            last = e
            time.sleep(3 * (i + 1))
    raise last


def fetch(cache):
    cache.mkdir(parents=True, exist_ok=True)
    sources = {p.stem: json.loads(p.read_text(encoding="utf-8")) for p in (ROOT / "schema" / "sources").glob("*.json")}
    failed = []
    for _, _, new in build_claims():
        for ci in new["citations"]:
            sil = ci["source_id"] == "src-sillok-wonmun"
            f = cache / (f"sillok_{ci['locator']}.json" if sil else f"web_{ci['source_id']}.json")
            if f.exists():
                continue
            try:
                if sil:
                    h = get(f"https://sillok.history.go.kr/id/{ci['locator']}")
                    blocks = [VC.strip(b) for b in re.findall(r'<div class="view-text"[^>]*>(.*?)</div>', h, flags=re.S)]
                    date_p = re.search(r'<p class="date">(.*?)</p>', re.sub(r"<!--.*?-->", "", h, flags=re.S), flags=re.S)
                    crumb = re.search(r"popErrorReport\('([^']+)'", h)
                    if len(blocks) < 2 or not (date_p and crumb):
                        raise ValueError("expected 국역 + 원문 blocks and a date header")
                    data = {"url": f"https://sillok.history.go.kr/id/{ci['locator']}",
                            "header": VC.strip(date_p.group(1)) + " | " + crumb.group(1),
                            "translation_ko": blocks[0], "original": blocks[1]}
                else:
                    url = sources[ci["source_id"]]["url"]
                    data = {"url": url, "text": html.unescape(VC.strip(get(url)))}  # entities (&lsquo; etc.) would hide verbatim quotes
                f.write_text(json.dumps(data, ensure_ascii=False), encoding="utf-8")
                time.sleep(0.7)
            except Exception as e:
                failed.append(f"{f.name}: {e}")
    return failed


def quotes_found(cache, new):
    miss = []
    for ci in new["citations"]:
        f = cache / (f"sillok_{ci['locator']}.json" if ci["source_id"] == "src-sillok-wonmun" else f"web_{ci['source_id']}.json")
        if not f.exists() or norm(ci["quote_original"]) not in norm(source_text(cache, ci)):
            miss.append(f"{f.name}: {ci['quote_original'][:60]}")
    return miss


def check(cache):
    import anthropic
    OUT.mkdir(parents=True, exist_ok=True)
    client = anthropic.Anthropic(api_key=VC.api_key(), max_retries=4)
    bad = 0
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
        res = VC.verify(client, cache, new["statement"], new)
        f.write_text(json.dumps({"ref": ref, "statement": new["statement"], **res}, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        print(ref, res["verdict"], [p["type"] for p in res["problems"]], flush=True)
    return bad


def verdicts():
    out = {}
    for rec, _, new in build_claims():
        f = OUT / f"{Path(rec).stem}_{new['claim_id']}.json"
        out[f"{Path(rec).stem}#{new['claim_id']}"] = json.loads(f.read_text(encoding="utf-8")) if f.exists() else None
    return out


def apply(cache):
    v = verdicts()
    not_ok = {k: (d["verdict"] if d else "no check file") for k, d in v.items() if not d or d["verdict"] != "supported"}
    if not_ok:
        sys.exit(f"ABORT: every new claim must be 'supported' by the independent check first: {not_ok}")
    recs = {}
    for rec, old_id, new in build_claims():
        r = recs.setdefault(rec, json.loads((RECORDS / rec).read_text(encoding="utf-8")))
        ids = {c["claim_id"]: c for c in r["claims"]}
        if new["claim_id"] in ids:
            print("skip (exists)", rec, new["claim_id"])
            continue
        miss = quotes_found(cache, new)
        if miss:
            sys.exit(f"ABORT quote not found: {miss}")
        old = ids[old_id]
        verdict = v[f"{Path(rec).stem}#{new['claim_id']}"]
        new["verification"]["independent_of"]["note"] += f" Verdict: {verdict['verdict']}."
        old["review"] = {"status": "superseded", "notes": f"Superseded by {new['claim_id']} on {DAY}. {old['review'].get('notes', '')}".strip()}
        r["claims"].append(new)
        print("added", rec, new["claim_id"], "supersedes", old_id)
    for rec, old_id, new in build_claims():
        r = recs[rec]
        for top, key in REF_FIELDS:
            nodes = r.get(top, [])
            for node in (nodes if isinstance(nodes, list) else [nodes]):
                if key in node:
                    node[key] = [new["claim_id"] if x == old_id else x for x in node[key]]
    for rec, text in SUMMARY_TEXT.items():
        recs[rec]["summary"]["text"] = text
    for (rec, mid), why in MISCONCEPTION_WHY.items():
        next(m for m in recs[rec]["common_misconceptions"] if m["misconception_id"] == mid)["why"] = why
    for rec, r in recs.items():
        (RECORDS / rec).write_text(json.dumps(r, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    mode, cache = sys.argv[1], Path(sys.argv[2])
    if mode == "fetch":
        failed = fetch(cache)
        print(f"fetch: {len(failed)} failure(s)", *failed, sep="\n  ")
        sys.exit(1 if failed else 0)
    if mode == "check":
        sys.exit(1 if check(cache) else 0)
    if mode == "apply":
        apply(cache)
    else:
        sys.exit("mode must be fetch, check or apply")
