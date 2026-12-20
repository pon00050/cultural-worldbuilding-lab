"""Add the claim that Q3 made citable: the 九旒 crown in 세종실록 五禮 吉禮序例 (owner decision Q3, 2026-12-07).

Run:  python -B -I dossier/tools/apply_q3_claim_2026-12-07.py <cache_dir>

Adds ONE new draft claim (c011) to cwl-con-myeollyugwan. It supersedes nothing: c001 (EncyKorea) and c002 (1403 자문) stay
valid, and c011 is the primary-source statement of the same 9류 crown. Steps: fetch the article, re-find the quote
whitespace-insensitively, have claude-opus-5-5 check the claim (the drafter is claude-sonnet-5-5), and write only if the
verdict is 'supported'. Idempotent. Nothing here is human-reviewed.
"""
import importlib.util
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
_spec = importlib.util.spec_from_file_location("triage", Path(__file__).with_name("apply_triage_corrections_2026-12-07.py"))
T = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(T)
VC = T.VC
REC = "concept/cwl-con-myeollyugwan.json"
LOC = "wda_20002016_001"
RUN = "20261207-q3-claim"
OUT = ROOT / "dossier" / "verification" / "triage_corrections_2026-12-07" / "cwl-con-myeollyugwan_c011.json"

STATEMENT = ("『세종실록』 五禮 吉禮序例 冠冕圖의 '殿下冕服'은 국왕의 면복을 '玉圭'를 들고 '冕은 五色珠 九旒'이며 '旒마다 옥 9개(旒各九玉)'라고 "
             "적고, 이것이 '永樂 원년(1403)에 내려 준 제도에 의거한 것(依永樂元年賜與之制)'이라고 밝힌다.")
QUOTES = [("殿下冕服 【依永樂元年賜與之制。】 玉圭。冕五色珠九旒, 【旒各九玉。】",
           "전하의 면복. 영락 원년에 내려 준 제도에 의거했다. 옥규. 면은 오색주 구류이고, 류는 각기 9개의 옥으로 되어 있다")]
REASONING = ("This is the primary-source statement of the 9류 crown that c001 reports from EncyKorea. The article is an undated 五禮 "
             "序例 entry (id form allowed by Q3, 2026-12-07), so it fixes the rule and its Ming origin, not a date of use; "
             "c003 shows the crown in use in 1720. The '앞뒤 18류' that c001 takes from EncyKorea is not stated in this passage.")


def main(cache):
    cache = Path(cache)
    r = json.loads((T.RECORDS / REC).read_text(encoding="utf-8"))
    if any(c["claim_id"] == "c011" for c in r["claims"]):
        print("skip (exists) c011")
        return 0
    ci = T.sillok(LOC, QUOTES[0][0], QUOTES[0][1])
    claim = {"claim_id": "c011", "field": "physical.form", "statement": STATEMENT, "statement_lang": "ko", "status": "fact",
             "evidence_grade": "A", "confidence": "medium", "rank": "normal", "citations": [ci], "reasoning": REASONING,
             "verification": json.loads(json.dumps(T.VERIFICATION)),
             "provenance": {"agent_role": "extraction", "agent_type": "software", "generated_by": T.GEN, "run_id": RUN, "created_at": T.NOW},
             "review": {"status": "draft", "notes": "Added after Q3 made this article citable. Supports c001 and c002 and supersedes neither. "
                                                    "Awaiting owner review."},
             "qualifiers": {"when": "1403", "polity_status": "joseon_kingdom"}}
    claim["verification"]["independent_of"]["extraction_run_id"] = RUN
    f = cache / f"sillok_{LOC}.json"
    if not f.exists():
        h = T.get(f"https://sillok.history.go.kr/id/{LOC}")
        blocks = [VC.strip(b) for b in re.findall(r'<div class="view-text"[^>]*>(.*?)</div>', h, flags=re.S)]
        date_p = re.search(r'<p class="date">(.*?)</p>', re.sub(r"<!--.*?-->", "", h, flags=re.S), flags=re.S)
        crumb = re.search(r"popErrorReport\('([^']+)'", h)
        f.write_text(json.dumps({"url": f"https://sillok.history.go.kr/id/{LOC}", "header": VC.strip(date_p.group(1)) + " | " + crumb.group(1),
                                 "translation_ko": blocks[0], "original": blocks[1]}, ensure_ascii=False), encoding="utf-8")
    if T.quotes_found(cache, claim):
        sys.exit("ABORT quote not found in the fetched article")
    if OUT.exists():
        res = json.loads(OUT.read_text(encoding="utf-8"))
    else:
        import anthropic
        client = anthropic.Anthropic(api_key=VC.api_key(), max_retries=4)
        res = {"ref": "cwl-con-myeollyugwan#c011", "statement": STATEMENT, **VC.verify(client, cache, STATEMENT, claim)}
        OUT.parent.mkdir(parents=True, exist_ok=True)
        OUT.write_text(json.dumps(res, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print("check:", res["verdict"], [p["type"] + ": " + p["detail"][:160] for p in res["problems"]])
    if res["verdict"] != "supported":
        sys.exit("ABORT: the independent check did not return 'supported'")
    claim["verification"]["independent_of"]["note"] += " Verdict: supported."
    r["claims"].append(claim)
    r["summary"]["based_on_claims"].append("c011")
    r["summary"]["text"] = r["summary"]["text"].replace("(c001, c002) 이는", "(c001, c002, c011) 이는")
    (T.RECORDS / REC).write_text(json.dumps(r, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print("added c011")
    return 0


if __name__ == "__main__":
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    sys.exit(main(sys.argv[1]))
