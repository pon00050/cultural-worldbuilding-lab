"""Corrections for bongsudang-jinchan c003, c005 and c006 (review of record 6, 2026-12-07; owner: proceed per Claude's recommendations).

Run:  python -B -I dossier/tools/apply_bongsudang_fixes_2026-12-07.py <cache_dir>

The 2026-12-05 independent check marked all three 'partly supported'. I re-read each objection against the cited article and each was fair:
- c003: the 山呼 is called out (唱山呼); the king responds. The claim said the king "did the 山呼 himself".
- c005: the article says 親傳 (personally conveyed), not 올리고; it never says 창경궁; and 'second banquet' needs the 윤2월 13일 article cited with it.
- c006: the article says only 冠禮; 왕세자 comes from outside knowledge.
Each correction is a NEW draft claim that supersedes the old one; the old is marked superseded, never edited. Checked by claude-opus-5-5
(the drafter is claude-sonnet-5-5); written only if every verdict is 'supported'. Idempotent.
"""
import importlib.util
import sys
from pathlib import Path

_spec = importlib.util.spec_from_file_location("triage", Path(__file__).with_name("apply_triage_corrections_2026-12-07.py"))
T = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(T)

B = "event/cwl-evt-bongsudang-jinchan.json"
OWNER = "Chosen during review (owner: proceed per Claude's recommendations)."


def c008():
    return [T.sillok("wva_11902113_001", "○乙未/御奉壽堂, 進饌于惠慶宮。", "을미일에 봉수당에 나아가 혜경궁에게 진찬을 올리다"),
            T.sillok("wva_11906018_001", "○丁酉/御明政殿, 親傳致詞、箋文、表裏, 詣內殿, 行親上禮, 進饌于慈宮。",
                     "명정전에 나아가 친히 치사·전문·표리를 전하고, 내전에 나아가 친상례를 행하고 자궁에게 진찬하다")]


T.CORRECTIONS = [
    (B, "c003", "c007", None,
     "진찬에서 산호를 외치는 소리가 나면(唱山呼) 정조가 두 손을 이마에 얹고 '千歲, 千歲, 千千歲'라 했고, 천세를 부를 때마다 명부와 여관 이하가 "
     "선 자리에서 일제히 소리 내어 응했다.",
     None, "1795-04-02", None,
     "c003 said 정조 'did the 山呼 himself' and that the attendants 'joined voices with him'. In the article the 山呼 is called out (唱山呼) and "
     "the king responds with 千歲; the 명부 and 여관 answer at each 千歲. " + OWNER),
    (B, "c005", "c008", None,
     "같은 해 혜경궁에게는 진찬이 한 번 더 있었다. 6월 18일(양력 1795-08-02) 정조는 명정전에 나아가 친히 치사·전문·표리를 전하고 내전에서 "
     "자궁에게 진찬했다. 윤2월 13일 봉수당 진찬과 함께, 1795년에 혜경궁에게 올린 진찬은 적어도 두 번 있었고 '회갑연'은 하나가 아니다.",
     c008, "1795-08-02",
     "Interpretation, not in the articles: 명정전 is the main hall of 창경궁, so the 6월 18일 진찬 was held there; the articles name only 명정전 "
     "and the 내전. 'At least two' is the count of the two articles cited; the articles do not say there were no others.",
     "c005 said 올리고 where the article says 親傳 (personally conveyed), put the 6월 18일 진찬 in 창경궁 (the article names only 명정전 and the 내전), "
     "and called it the 'second' banquet while citing only the 6월 18일 article. The new claim cites both articles and states what they say. " + OWNER),
    (B, "c006", "c009", None,
     "1800년 1월 13일(정조 24) 관례 때의 예작(醴爵)은 을묘년 봉수당 진찬 때의 兕觥을 쓰라는 명이 내려졌다.",
     None, "1800",
     "Interpretation, not in the article: the 관례 was the crown prince's (the future 순조). The article names no person.",
     "c006 said the 관례 was the 왕세자's, but the article says only 冠禮. The new claim states what the article says and keeps the identification "
     "of the person in its reasoning as an inference. " + OWNER),
]
T.SUMMARY_TEXT = {
    B: "1795년 윤2월 13일(양력 4월 2일) 화성행궁 봉수당에서 정조가 혜경궁에게 올린 진찬(c001). 원행 일정으로 미리 계획되었고(c004), 산호에 맞춰 "
       "정조가 '千歲'를 외쳤다(c007). 같은 해 6월 18일에는 명정전과 내전에서 혜경궁에게 진찬이 한 번 더 있었다(c008)."}
T.MISCONCEPTION_WHY = {}

if __name__ == "__main__":
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    cache = Path(sys.argv[1])
    failed = T.fetch(cache)
    if failed:
        sys.exit(f"fetch failed: {failed}")
    if T.check(cache):
        sys.exit("a quote was not found")
    _build = T.build_claims

    def build():
        out = _build()
        for rec, old_id, new in out:
            if new["claim_id"] == "c008":  # the old place qualifier named 창경궁, which the articles do not
                new["qualifiers"].pop("where", None)
        return out
    T.build_claims = build
    T.apply(cache)
