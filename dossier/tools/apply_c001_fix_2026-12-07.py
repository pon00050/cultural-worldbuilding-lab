"""Owner-chosen fix for nangnamheon-yangnoyeon c001 (review walk-through, record 1, 2026-12-07).

Run:  python -B -I dossier/tools/apply_c001_fix_2026-12-07.py <cache_dir>

The independent check found that c001's clause "봉수당 진찬 다음 날이다" is not in c001's own citation. The owner chose to draft a
correction that cites the 진찬 article too. This adds ONE new draft claim (c009) that supersedes c001, with both citations; the old
claim is marked superseded, never edited. The new claim is checked by claude-opus-5-5 (the drafter is claude-sonnet-5-5) and is
written only if the verdict is 'supported'. Idempotent. Nothing here is human-reviewed.
"""
import copy
import importlib.util
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
_spec = importlib.util.spec_from_file_location("triage", Path(__file__).with_name("apply_triage_corrections_2026-12-07.py"))
T = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(T)
VC = T.VC
REC = "event/cwl-evt-nangnamheon-yangnoyeon.json"
RUN = "20261207-c001-fix"
OUT = ROOT / "dossier" / "verification" / "triage_corrections_2026-12-07" / "cwl-evt-nangnamheon-yangnoyeon_c009.json"
STATEMENT = ("1795년 윤2월 14일(양력 1795-04-03) 정조는 화성행궁 낙남헌에서 양로연을 베풀었다. 바로 전날인 윤2월 13일(乙未)에는 같은 "
             "행궁의 봉수당에서 혜경궁에게 진찬을 올렸다.")
REASON = ("c001 ended with 'the day after the 봉수당 진찬', but its only citation (the 양로연 article) does not mention the 진찬. The new claim "
          "cites the 윤2월 13일 article (乙未), which records the 진찬 at 봉수당, next to the 14일 article (丙申).")


def main(cache):
    cache = Path(cache)
    p = T.RECORDS / REC
    r = json.loads(p.read_text(encoding="utf-8"))
    if any(c["claim_id"] == "c009" for c in r["claims"]):
        print("skip (exists) c009")
        return 0
    old = next(c for c in r["claims"] if c["claim_id"] == "c001")
    cites = [dict(copy.deepcopy(old["citations"][0]), accessed=T.DAY),
             T.sillok("wva_11902113_001", "○乙未/御奉壽堂, 進饌于惠慶宮。", "을미일에 봉수당에 나아가 혜경궁에게 진찬을 올리다")]
    new = {"claim_id": "c009", "field": old["field"], "statement": STATEMENT, "statement_lang": "ko", "status": old.get("status", "fact"),
           "evidence_grade": old["evidence_grade"], "confidence": "medium", "rank": "normal", "citations": cites,
           "verification": json.loads(json.dumps(T.VERIFICATION)),
           "provenance": {"agent_role": "extraction", "agent_type": "software", "generated_by": T.GEN, "run_id": RUN, "created_at": T.NOW},
           "review": {"status": "draft", "notes": f"Supersedes c001. {REASON} Chosen by the owner during review. Awaiting owner review."},
           "qualifiers": copy.deepcopy(old["qualifiers"])}
    new["verification"]["independent_of"]["extraction_run_id"] = RUN
    new["supersedes"] = {"claim_ref": "c001", "reason": REASON, "actor": RUN, "date": T.DAY}
    if T.quotes_found(cache, new):
        sys.exit(f"ABORT quote not found: {T.quotes_found(cache, new)}")
    if OUT.exists():
        res = json.loads(OUT.read_text(encoding="utf-8"))
    else:
        import anthropic
        client = anthropic.Anthropic(api_key=VC.api_key(), max_retries=4)
        res = {"ref": "cwl-evt-nangnamheon-yangnoyeon#c009", "statement": STATEMENT, **VC.verify(client, cache, STATEMENT, new)}
        OUT.write_text(json.dumps(res, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print("check:", res["verdict"], [x["type"] + ": " + x["detail"][:200] for x in res["problems"]])
    if res["verdict"] != "supported":
        sys.exit("ABORT: the independent check did not return 'supported'")
    new["verification"]["independent_of"]["note"] += " Verdict: supported."
    old["review"] = {"status": "superseded", "notes": f"Superseded by c009 on {T.DAY}. {old['review'].get('notes', '')}".strip()}
    r["claims"].append(new)
    for top, key in (("summary", "based_on_claims"), ("conflicts", "claim_ids"), ("common_misconceptions", "corrected_by_claims"),
                     ("worldbuilding", "based_on_claims")):
        nodes = r.get(top, [])
        for node in (nodes if isinstance(nodes, list) else [nodes]):
            if key in node:
                node[key] = ["c009" if x == "c001" else x for x in node[key]]
    r["summary"]["text"] = r["summary"]["text"].replace("1795년 윤2월 14일(양력 4월 3일) 낙남헌 양로연(c001).",
                                                       "1795년 윤2월 14일(양력 4월 3일) 낙남헌 양로연이고, 전날 13일에는 봉수당 진찬이 있었다(c009).")
    p.write_text(json.dumps(r, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print("added c009")
    return 0


if __name__ == "__main__":
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    sys.exit(main(sys.argv[1]))
