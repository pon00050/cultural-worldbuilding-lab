"""Apply the corrections confirmed in the 2026-12-05 review-prep run (owner: "proceed as per your call").

Run:  python -B -I dossier/tools/apply_review_prep_2026-12-05.py <cache_dir>

Each correction is a NEW draft claim with `supersedes`; the old claim is marked superseded, never edited in place.
Record-level references (summary, conflicts, misconceptions) move to the new claim. Every quote is re-found,
whitespace-insensitively, in the source text fetched by verify_claims.py before anything is written; a miss aborts.
Idempotent: a correction whose new claim already exists is skipped. Nothing here is human-reviewed.
"""
import copy
import importlib.util
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
_spec = importlib.util.spec_from_file_location("verify_claims", Path(__file__).with_name("verify_claims.py"))
VC = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(VC)
RUN ="20261205-review-prep"
NOW = "2026-12-05T18:00:00+09:00"
GEN = {"model": "claude-opus-5-5", "provider": "Anthropic", "date": "2026-12-05"}
CREDIT = ("본 저작물은 '교육부 국사편찬위원회'에서 '2022년' 작성하여 공공누리 제1유형으로 개방한 '교육부 국사편찬위원회_조선왕조실록 "
          "정보_실록원문(작성자: 국사편찬위원회)'을 이용하였으며, 해당 저작물은 '공공데이터포털, "
          "https://www.data.go.kr/data/15053647/fileData.do'에서 무료로 다운받으실 수 있습니다.")


def norm(s):
    return re.sub(r"\s", "", s)


def sillok(locator, quote, gloss):
    return {"source_id": "src-sillok-wonmun", "locator": locator, "locator_type": "sillok_article_id",
            "quote_original": quote, "quote_rights": {"content_layer": "original_text", "excerpt_chars": len(quote)},
            "read_method": "full_text", "supports": "supports", "accessed": "2026-12-05",
            "quote_translation": gloss, "translation_by": "agent"}


def web(source_id, locator, quote):
    return {"source_id": source_id, "locator": locator, "locator_type": "section",
            "quote_original": quote, "quote_rights": {"content_layer": "secondary_text", "excerpt_chars": len(quote)},
            "read_method": "full_text", "supports": "supports", "accessed": "2026-12-05"}


VERIFICATION = {"verifier_type": "agent", "verified_on": "2026-12-05", "run_id": "20261205-quote-recheck",
                "independent_of": {"extraction_run_id": RUN, "used_different_source": False,
                                   "note": "Each quote was re-found (whitespace-insensitive) in the page text fetched from its source by "
                                           "dossier/tools/apply_review_prep_2026-12-05.py, and the claim was also read against the source "
                                           "by claude-sonnet-5-5 in dossier/verification/. The drafting was done by the same model and session, so this checks the quote, not the reading."}}

# (record path, old claim, new claim id, field, statement, citations, grade, extra keys, reason)
CORRECTIONS = [
    ("concept/cwl-con-cheonse-manse.json", "c004", "c009", "practice",
     "18세기 조정에서 신하들이 왕에게 부르는 산호는 千歲였다. 1766년 영조의 숭정전 진연에서 왕세손 이하 신하들은 '千歲, 千歲, 千千歲'를 "
     "불렀고, 1794년 정월에는 가자된 321명이 정조 앞에서 千歲를 불렀다. 1795년 봉수당 진찬에서는 정조 자신이 같은 산호로 혜경궁에게 千歲를 불렀다.",
     [sillok("wua_14208027_002", "贊儀唱山呼, 王世孫以下參宴諸臣, 拱手加額曰千歲, 唱山呼曰千歲, 唱再山呼曰千千歲。",
             "찬의가 산호를 외치니 왕세손 이하 잔치에 참여한 신하들이 두 손을 이마에 얹고 천세라 하고, 산호에 천세, 재산호에 천천세라 하다"),
      sillok("wva_11801001_009", "是日陞資者, 三百二十一人, 皆呼千歲。", "이날 품계가 오른 321명이 모두 천세를 부르다"),
      sillok("wva_11902113_001", "唱山呼, 上拱手加額曰千歲", "산호를 외치니 임금이 두 손을 이마에 얹고 천세라 하다 (임금이 혜경궁에게)")],
     "A", {"qualifiers": {"when": "1766/1795", "polity_status": "joseon_kingdom"}},
     "c004's evidence showed the king acclaiming his mother, and elders acclaiming an unnamed recipient; it did not show "
     "subjects acclaiming the king. The new quotes do (found by the c004 search, dossier/c004_candidates_2026-12-05.md)."),
    ("concept/cwl-con-cheonse-manse.json", "c005", "c010", "variation",
     "예외: 1392년 7월 16일(乙未) 저녁, 추대하러 온 백관이 태조의 사저에 들어가 늘어서 절하고 북을 치며 '萬歲'를 불렀다. "
     "태조는 아직 왕위를 받아들이지 않은 때였고, 수창궁 즉위는 다음 날(17일 丙申)이다.",
     [sillok("waa_10107017_001", "乙未, 裵克廉、趙浚與鄭道傳", "을미일에 배극렴·조준이 정도전 등과"),
      sillok("waa_10107017_001", "至晩, 克廉等排門直入內庭", "저녁이 되자 배극렴 등이 문을 밀치고 곧장 내정으로 들어오다"),
      sillok("waa_10107017_001", "百官羅拜, 擊皷呼萬歲, 太祖甚恐", "백관이 늘어서 절하고 북을 치며 만세를 부르니 태조가 매우 두려워하다"),
      sillok("waa_10107017_001", "至是日, 太祖不獲已幸壽昌宮", "이날(17일)에 이르러 태조가 마지못해 수창궁으로 가다")],
     "A", {"qualifiers": {"when": "1392", "polity_status": "joseon_kingdom"},
           "counter_examples": [{"source_id": "src-sillok-wonmun", "locator": "waa_10107017_001", "when": "1392",
                                 "quote_original": "擊皷呼萬歲", "read_method": "full_text",
                                 "note": "Acclamation at 태조's residence on the evening before his accession, before Ming investiture and before any Joseon rite was written."}]},
     "c005 put the 萬歲 on 7월 17일, the accession day. In the article the acclamation falls in the 乙未 (16th) section, "
     "at 太祖's residence in the evening; the 壽昌宮 accession follows on the 17th (main-session read of the 원문, 2026-12-05)."),
    ("event/cwl-evt-nangnamheon-yangnoyeon.json", "c003", "c008", None,
     "정조는 '내가 마땅히 노인들을 위해 일어서겠다(予當爲群老興)'고 하고 악차(幄次) 앞에 좌탑(座榻)을 놓게 하여 노인을 높이는 뜻을 보였다. "
     "통례가 꿇어앉아 노인들을 위해 일어서기를 청하자 정조는 좌탑 위에 일어섰다가 자리로 돌아갔다.",
     [sillok("wva_11902114_002", '上曰: "予當爲群老興。" 設座榻於幄次之前, 以示尊年之意。',
             "임금이 '내가 마땅히 노인들을 위해 일어서겠다' 하고, 악차 앞에 좌탑을 설치하여 나이를 높이는 뜻을 보이다"),
      sillok("wva_11902114_002", "通禮跪, 啓請爲群老興, 上興立於榻上, 還陞座。",
             "통례가 꿇어앉아 노인들을 위해 일어서기를 아뢰어 청하니, 임금이 좌탑 위에 일어섰다가 다시 자리에 오르다")],
     "A", {},
     "c003 said the king set a chair in front of his seat and stood up as he spoke. The source has a 座榻 set in front "
     "of the 幄次, and the king standing on it later, at the 通禮's request (flagged by the claim check; confirmed in the 원문)."),
    ("group/cwl-grp-jangyongyeong.json", "c008", "c016", None,
     "장용영은 정조 사후 1802년(순조 2) 혁파되었다. 우리역사넷에 따르면 1801년 공노비 혁파로 생긴 재정 결손을 장용영이 대신 지급하게 되었고, "
     "1년 뒤 영의정 심환지가 혁파를 제기하여 의정들이 찬성하자 대왕대비 정순왕후가 혁파를 명령하였다.",
     [web("src-urihistory-jangyongyeong", "순조대 장용영의 혁파",
          "1801년(순조 1) 공노비가 혁파되자, 발생하는 재정 결손분을 장용영에서 대신 지급하는 조치가 취해졌다. 그리고 1년 뒤 장용영의 혁파는 영의정 심환지에 의해 제기되었다."),
      web("src-urihistory-jangyongyeong", "순조대 장용영의 혁파",
          "이러한 심환지의 주장에 의정들이 찬성하자 대왕대비 정순왕후(貞純王后) 김씨는 장용영의 혁파를 명령하였다.")],
     "B", {},
     "c008 said 우리역사넷 describes a 1801 funding cut. The page says 장용영 was made to pay the shortfall left by the "
     "1801 abolition of public slavery: the reverse direction (flagged by the claim check; confirmed on the page)."),
    ("concept/cwl-con-cheonse-manse.json", "c007", "c011", None,
     "태조–철종실록의 날짜가 있는 기사 가운데 呼萬歲가 나오는 기사는 21개(25회)이다(총서 1건과 오례 2건 제외). 분류하면 황제·명청 관련 의식과 "
     "사건 6–7건, 중국 고사·전례 인용 2–4건, 왕에게 바친 가요·시부 8–11건, 반정 즉위일 2건이다. 범위가 생기는 것은 세 기사 때문이다. "
     "1429년 악장 「가성덕」은 왕의 연회 노래이지만 萬歲가 사대(事大) 대목에서 황제를 향하고, 1475·1476년 병풍 시문은 왕에게 바친 글이지만 "
     "萬歲가 중국 군주의 고사에 속한다. 어느 쪽으로 세든 '萬歲는 황제에게만'이라는 규칙은 의례의 산호에는 대체로 맞지만, 왕에게 바친 가요·시부에서는 조선 왕에게도 萬歲가 쓰였다.",
     [sillok("wga_10611004_001", "無小無大, 士女雲靄, 爭呼萬歲。", "작은 이 큰 이 없이 사녀들이 구름처럼 모여 다투어 만세를 부르다"),
      sillok("wia_10701010_001", "山呼萬歲獻瑤觴", "산호 만세하며 옥잔을 올리다"),
      sillok("wda_11106008_004", "三呼萬歲景何如? 事大惟謹", "세 번 만세를 부르는 광경이 어떠한가? 사대를 오직 삼가니 (1429 「가성덕」, 판단이 갈리는 기사)")],
     "A", {"corpus_counts": [{"term": "呼萬歲", "corpus": "조선왕조실록 원문, 태조–철종, 날짜가 있는 기사 (총서·오례 제외)",
                               "source_id": "src-sillok-wonmun", "count_articles": 21, "count_occurrences": 25,
                               "match_rule": "contiguous string 呼萬歲 in the 원문 search of sillok.history.go.kr; known-answer waa_10107017_001 present, nonsense XQZJ = 0; 24 태조–철종 hits minus 총서 waa_000066 and 五禮 wda_20005001, wda_20005003",
                               "run_on": "2026-12-05", "run_id": RUN}],
           "reasoning": "Article list with classes (dossier/c007_hoMansei_table_2026-12-05.md): E 황제·명청 wda_11003019_002, "
                        "wda_13201028_002, wfa_10304022_003, wna_12912007_004, woa_11404018_002, wpa_12205023_003, and the close call "
                        "wda_11106008_004 (1429 「歌聖德」); P 중국 고사 wua_15001002_002, wva_11610020_001, and the close calls "
                        "wia_10611027_001 (1475) and wia_10710021_008 (1476); S 가요·시부 wda_11504023_001, wga_10402012_001, "
                        "wga_10611004_001, wga_11003021_001, wga_11109013_002, wia_10701010_001, wia_11808005_002, wia_11901122_001; "
                        "C 반정 즉위일 waa_10107017_001, wka_10109002_001. Each close call is counted in both groups it could fall into, "
                        "which gives the ranges."},
     "c007 gave a single split (6/4/9/2) without stating its scope or keeping its article list, so it could not be "
     "checked. A re-run of the search reproduced the 21 articles and 25 occurrences. It showed that the split depends on "
     "three close calls, which the new claim states as ranges with the article list."),
]

# record-level references that must follow each correction (summary, conflicts, misconceptions, worldbuilding)
REF_FIELDS = [("summary", "based_on_claims"), ("conflicts", "claim_ids"), ("common_misconceptions", "corrected_by_claims"),
              ("worldbuilding", "based_on_claims")]
SUMMARY_TEXT = {
    "concept/cwl-con-cheonse-manse.json":
        "조선 조정의 의례에서 왕에게 부르는 산호는 千歲·千千歲였고(c001, c009), 황제 관련 의례는 萬歲였다(c002). 태조는 1397년 황제 생일에 "
        "자신에게 천세를 부르지 못하게 했다(c003). 예외는 1392년 추대 전날 저녁 태조의 사저와 1506년 반정 즉위일(c010, c006), 그리고 왕에게 바친 가요·시부(c011)다.",
    "event/cwl-evt-nangnamheon-yangnoyeon.json":
        "1795년 윤2월 14일(양력 4월 3일) 낙남헌 양로연(c001). 노인 389명(c002)에게 노란 수건과 비단을 주고(c004), 왕이 노인을 위해 좌탑 위에 일어섰으며(c008), "
        "노인들은 춤추며 천세를 외쳤다(c006). 왕은 이를 혜경궁의 은혜로 돌렸다(c005).",
}


def main(cache):
    cache = Path(cache)
    recs = {}
    for path, old_id, new_id, field, stmt, cites, grade, extra, reason in CORRECTIONS:
        rec = recs.setdefault(path, json.loads((ROOT / "dossier/records" / path).read_text(encoding="utf-8")))
        ids = {c["claim_id"]: c for c in rec["claims"]}
        if new_id in ids:
            print("skip (exists)", path, new_id)
            continue
        if new_id in ids or old_id not in ids:
            sys.exit(f"ABORT {path}: {old_id} missing or {new_id} taken")
        for ci in cites:  # re-find every quote in the fetched source text
            f = cache / (f"sillok_{ci['locator']}.json" if ci["source_id"] == "src-sillok-wonmun" else f"web_{ci['source_id']}.json")
            if not f.exists() and ci["source_id"] == "src-sillok-wonmun":  # newly cited article: fetch it as the checker does
                h = VC.get(f"https://sillok.history.go.kr/id/{ci['locator']}")
                blocks = [VC.strip(b) for b in re.findall(r'<div class="view-text"[^>]*>(.*?)</div>', h, flags=re.S)]
                f.write_text(json.dumps({"original": blocks[1]}, ensure_ascii=False), encoding="utf-8")
            d = json.loads(f.read_text(encoding="utf-8"))
            text = d.get("original") or d.get("text", "")
            if norm(ci["quote_original"]) not in norm(text):
                sys.exit(f"ABORT quote not found in {f.name}: {ci['quote_original']}")
        old = ids[old_id]
        new = {"claim_id": new_id, "field": field or old["field"], "statement": stmt, "statement_lang": "ko",
               "status": old.get("status", "fact"), "evidence_grade": grade, "confidence": "medium", "rank": "normal",
               "citations": cites, "verification": copy.deepcopy(VERIFICATION),
               "provenance": {"agent_role": "extraction", "agent_type": "software", "generated_by": GEN, "run_id": RUN, "created_at": NOW},
               "review": {"status": "draft", "notes": f"Supersedes {old_id}. {reason} Awaiting owner review."},
               "qualifiers": copy.deepcopy(old.get("qualifiers", {}))}
        new.update(copy.deepcopy(extra))
        new["supersedes"] = {"claim_ref": old_id, "reason": reason, "actor": RUN, "date": "2026-12-05"}
        old["review"] = {"status": "superseded", "notes": f"Superseded by {new_id} on 2026-12-05. {old['review'].get('notes', '')}".strip()}
        rec["claims"].append(new)
        print("added", path, new_id, "supersedes", old_id)
    for path, old_id, new_id, *_ in CORRECTIONS:  # move every record-level reference to the new claim
        rec = recs[path]
        for top, key in REF_FIELDS:
            nodes = rec.get(top, [])
            for node in (nodes if isinstance(nodes, list) else [nodes]):
                if key in node:
                    node[key] = [new_id if x == old_id else x for x in node[key]]
    for path, text in SUMMARY_TEXT.items():
        recs[path]["summary"]["text"] = text
    cm = recs["concept/cwl-con-cheonse-manse.json"]
    for x in cm.get("conflicts", []):
        x["description"] = "The rite says 千歲 for the king, but courtiers shouted 萬歲 during the two coups that put a king on the throne."
        x["resolution_note"] = ("Both acclamations happened outside the written rite (1392 at 太祖's residence the evening before his "
                                "accession, before any Joseon rite; 1506 at a coup). They are exceptions, not evidence that 萬歲 was the norm.")
    for path, rec in recs.items():
        (ROOT / "dossier/records" / path).write_text(json.dumps(rec, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    src_f = ROOT / "schema/sources/src-sillok-wonmun.json"
    src = json.loads(src_f.read_text(encoding="utf-8"))
    layer = next(l for l in src["rights"] if l["content_layer"] == "original_text")
    if layer.get("attribution_text") != CREDIT:
        layer["attribution_text"] = CREDIT
        layer["terms_checked_on"] = "2026-12-05"
        layer["note"] = ("Bulk licence KOGL 제1유형 (인공지능 학습용), read on data.go.kr 2026-12-05. The dataset page gives no credit "
                         "line of its own; attribution_text fills the KOGL Type 1 template (kogl.or.kr/info/licenseType1.do), taking "
                         "'OO년' as the portal registration year 2022. The file as distributed includes NIKH 표점·교감.")
        src_f.write_text(json.dumps(src, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        print("credit line set in", src_f.name)


if __name__ == "__main__":
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    main(sys.argv[1])
