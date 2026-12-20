"""Close four explainer gaps with primary 실록 evidence (2026-12-05; owner: proceed with everything except final calls).

Run:  python -B -I dossier/tools/apply_gap_closures_2026-12-05.py <cache_dir>

Evidence: dossier/gap_search_empire_deposed_2026-12-05.md (agent search with controls). Every quote below is re-found,
whitespace-insensitively, in its article fetched from sillok.history.go.kr before anything is written; a miss aborts.
New claims are drafts; gaps are closed with the claims that answer them, and one new open gap records where the
12류 evidence must come from. Idempotent: an existing claim id is skipped.
"""
import copy
import importlib.util
import json
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]


def mod(name, f):
    s = importlib.util.spec_from_file_location(name, HERE / f)
    m = importlib.util.module_from_spec(s)
    s.loader.exec_module(m)
    return m


A = mod("apply_prep", "apply_review_prep_2026-12-05.py")  # reuses sillok(), VERIFICATION, RUN, GEN
VC = mod("verify_claims", "verify_claims.py")
CAVEAT = ("고종실록·순종실록(부록 포함)은 1927–1935년 이왕직(일제강점기)이 편찬했으므로 용어 선택에 편찬 주체의 관점이 반영되었을 수 있다.")

SEARCH = {"corpus": "조선왕조실록 원문, 고종실록·순종실록·순종실록부록 (sillok.history.go.kr 원문 검색, ids wza_/wzb_/wzc_)",
          "source_id": "src-sillok-wonmun", "match_rule": "site 원문 search for the contiguous string; hits filtered by id prefix",
          "run_on": "2026-12-05", "run_id": A.RUN,
          "known_answer_control": {"query": "上薨 (expected: 세종's death wda_13202017_001 among the hits)", "hit_count": 14},
          "nonsense_control": {"query": "XQZJ", "hit_count": 0}}

NEW = {
    "concept/cwl-con-cheonse-manse.json": {
        "claims": [
            ("c012", "change_event",
             "1897년 10월 12일 고종의 황제 즉위식에서 산호는 '山呼萬歲, 山呼萬歲, 再山呼萬萬歲'였다. 대한제국 선포와 함께 군주에게 부르는 산호가 千歲에서 萬歲로 바뀌었다. " + CAVEAT,
             [("wza_13410012_001", "山呼萬歲, 山呼萬歲, 再山呼萬萬歲", "산호 만세, 산호 만세, 재산호 만만세")],
             "A", {"when": "1897-10-12", "polity_status": "korean_empire"}),
            ("c013", "practice",
             "왕국 시기의 고종에게도 산호는 千歲였다. 고종 31년(1894) 2월 7일 의식에서 '三叩頭山呼千歲, 再山呼千千歲'를 하였다. " + CAVEAT,
             [("wza_13102007_001", "三叩頭山呼千歲, 再山呼千千歲", "세 번 머리를 조아리고 산호 천세, 재산호 천천세")],
             "A", {"when": "1894", "polity_status": "joseon_kingdom"}),
        ],
        "close": {"g001": ["c012", "c013"]},
    },
    "concept/cwl-con-hung-seungha.json": {
        "claims": [
            ("c007", "variation",
             "왕위에서 쫓겨난 임금의 죽음은 왕의 공식 대신 卒·死로 적혔다. 노산군(단종, 1457)은 '自縊而卒', 연산군(1506)은 '因疫疾而死', "
             "광해군(1641)은 '卒于濟州'로 적혔다.",
             [("wga_10310021_002", "魯山聞之, 亦自縊而卒", "노산군이 이를 듣고 또한 스스로 목매어 죽다"),
              ("wka_10111008_002", "燕山君, 因疫疾而死", "연산군이 역질로 죽다"),
              ("wpa_11907010_001", "光海君以是月初一日乙亥, 卒于濟州圍內", "광해군이 이달 초하루 을해일에 제주 위리 안에서 죽다")],
             "A", {"when": "1457/1641", "polity_status": "joseon_kingdom"}),
            ("c008", "variation",
             "복위된 단종의 죽음은 대한제국 시기의 글에서 '昇遐'로 적혔다(1900년 '丁丑十月, 端廟昇遐'). 같은 죽음이 1457년 기사에서는 '卒'이었다.",
             [("wza_13705011_003", "丁丑十月, 端廟昇遐", "정축년 10월에 단종께서 승하하시다")],
             "A", {"when": "1900", "polity_status": "korean_empire"}),
            ("c009", "variation",
             "고종(1919년 1월 21일)과 순종(1926년 4월 25일)의 죽음은 순종실록부록의 날짜 기사에서 '薨'으로 적혔다. 애책문 같은 의례 글에는 '昇遐'가 쓰였다. " + CAVEAT,
             [("wzc_11201021_002", "太王殿下薨于德壽宮之咸寧殿", "태왕 전하가 덕수궁 함녕전에서 훙서하다"),
              ("wzc_11904025_001", "薨于昌德宮之大造殿", "창덕궁 대조전에서 훙서하다"),
              ("wzc_11203004_003", None, "고종 애책문 가운데 '昇遐'가 쓰인 대목")],
             "A", {"when": "1919/1926", "polity_status": "colonial"}),
        ],
        "close": {"g001": ["c007", "c008"], "g002": ["c009"]},
    },
    "concept/cwl-con-myeollyugwan.json": {
        "claims": [
            ("c009", "physical.form",
             "1897년 10월 12일 고종의 황제 즉위식 기사는 '十二章袞冕'을 올렸다고 적는다. 十二章은 곤복에 수놓은 12가지 문양이며, 면류관의 류(旒) 수는 이 기사에 적혀 있지 않다. " + CAVEAT,
             [("wza_13410012_001", "舜澤進十二章袞冕, 加于聖躬", "심순택이 십이장 곤면을 올려 성궁에 더하다")],
             "A", {"when": "1897-10-12", "polity_status": "korean_empire"}),
            ("c010", "terminology",
             "고종실록·순종실록(부록 포함)에는 '十二旒'가 나오지 않는다. 旒가 나오는 58건도 면류관의 류 수를 황제에 대해 적지 않는다. "
             "12류 면류관의 근거는 실록 밖(예: 『대한예전』)에서 찾아야 한다.",
             [], "D", {"when": "1897/1910", "polity_status": "korean_empire"}),
        ],
        "close": {"g001": ["c009", "c010"]},
        "new_gap": {"gap_id": "g002", "question": "Which primary source states the 12류 crown for the Korean emperor (e.g. 『大韓禮典』 冕服 圖說), since the 실록 records only 十二章袞冕?",
                    "why_it_matters": "c004/c005 (12류 from 1897) rest on EncyKorea and 실록위키; the 실록 does not confirm the count (c009, c010).",
                    "candidate_sources": ["『大韓禮典』 (장서각/규장각 digital images)"], "needs_physical_access": False, "status": "open",
                    "note": "Opened 2026-12-05 by the gap search."},
    },
}
NEGATIVE = {("concept/cwl-con-myeollyugwan.json", "c010"): {
    "attestation": {"status": "not_attested_in_searched_corpus",
                    "search_log": [dict(SEARCH, query=q, hit_count=0) for q in ("十二旒", "冕十二旒", "十二旒冕", "旒十二", "十二旒袞冕")]},
    "reasoning": "Measured absence with controls in the 고종·순종 실록 (all five strings 0; known answer 上薨 14, nonsense XQZJ 0). "
                 "All 58 旒 hits in 고종/순종 and the 부록 were read: 綴旒 metaphors, an 1882 crown-prince 冕旒冠, a foreign decoration, "
                 "rhetoric; none gives the emperor's tassel count. The 1897 enthronement article has 十二章袞冕 (c009). Evidence: "
                 "dossier/gap_search_empire_deposed_2026-12-05.md."}}


def text_of(cache, locator):
    f = cache / f"sillok_{locator}.json"
    if not f.exists():
        h = VC.get(f"https://sillok.history.go.kr/id/{locator}")
        blocks = [VC.strip(b) for b in re.findall(r'<div class="view-text"[^>]*>(.*?)</div>', h, flags=re.S)]
        f.write_text(json.dumps({"original": blocks[1]}, ensure_ascii=False), encoding="utf-8")
    return json.loads(f.read_text(encoding="utf-8"))["original"]


def main(cache):
    cache = Path(cache)
    for path, spec in NEW.items():
        p = ROOT / "dossier/records" / path
        rec = json.loads(p.read_text(encoding="utf-8"))
        ids = {c["claim_id"] for c in rec["claims"]}
        for cid, field, stmt, quotes, grade, qual in spec["claims"]:
            if cid in ids:
                print("skip (exists)", path, cid)
                continue
            cites = []
            for loc, quote, gloss in quotes:
                t = text_of(cache, loc)
                if quote is None:  # take the exact span around the first 昇遐 in the article
                    i = t.find("昇遐")
                    if i < 0:
                        sys.exit(f"ABORT 昇遐 not in {loc}")
                    quote = t[max(0, i - 8): i + 4].strip()
                if re.sub(r"\s", "", quote) not in re.sub(r"\s", "", t):
                    sys.exit(f"ABORT quote not found in {loc}: {quote}")
                cites.append(A.sillok(loc, quote, gloss))
            c = {"claim_id": cid, "field": field, "statement": stmt, "statement_lang": "ko", "status": "fact",
                 "evidence_grade": grade, "confidence": "medium", "rank": "normal", "citations": cites,
                 "verification": copy.deepcopy(A.VERIFICATION) if cites else {"verifier_type": "none"},
                 "provenance": {"agent_role": "extraction", "agent_type": "software", "generated_by": A.GEN, "run_id": A.RUN, "created_at": A.NOW},
                 "review": {"status": "draft", "notes": "Added 2026-12-05 to close an explainer gap; evidence in dossier/gap_search_empire_deposed_2026-12-05.md. Awaiting owner review."},
                 "qualifiers": qual}
            c.update(copy.deepcopy(NEGATIVE.get((path, cid), {})))
            rec["claims"].append(c)
            print("added", path, cid)
        for g in rec["gaps"]:
            if g["gap_id"] in spec["close"] and g["status"] != "closed":
                g["status"] = "closed"
                g["closed_by_claims"] = spec["close"][g["gap_id"]]
                g["note"] = (g.get("note", "") + " Closed 2026-12-05 by the gap search (dossier/gap_search_empire_deposed_2026-12-05.md).").strip()
        if spec.get("new_gap") and spec["new_gap"]["gap_id"] not in {g["gap_id"] for g in rec["gaps"]}:
            rec["gaps"].append(spec["new_gap"])
        p.write_text(json.dumps(rec, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    main(sys.argv[1])
