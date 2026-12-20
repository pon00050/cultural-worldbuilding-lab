"""Corrections for jangyongyeong c003, c010 and c012 (review of record 5, 2026-12-07; owner: proceed per Claude's recommendations).

Run:  python -B -I dossier/tools/apply_jangyongyeong_fixes_2026-12-07.py <cache_dir>

- c012 (A): the independent check found "이것이 외영/내영 체제의 시작이다" is not in the article, and that the 유수 also held 행궁정리사
  with a 판관 added. The new claim states only what the 원문 says; the inference moves to `reasoning`.
- c003 (C, read as a model summary): the 우리역사넷 장용영 page was read in full on 2026-12-07. It dates the renaming to 1788 and the
  transfers separately (용호영 1791, 호위청 1793); the old claim fused them. The new claim is graded B (secondary, full text).
- c010 (C, search snippet, page never read): the 우리역사넷 신편 한국사 page was read in full on 2026-12-07. The new claim states the
  author's assessment as the page words it, graded B.
Each is a NEW draft claim that supersedes the old; the old is marked superseded, never edited. Checked by claude-opus-5-5 (the drafter
is claude-sonnet-5-5); written only if every verdict is 'supported'. Idempotent.
"""
import importlib.util
import sys
from pathlib import Path

_spec = importlib.util.spec_from_file_location("triage", Path(__file__).with_name("apply_triage_corrections_2026-12-07.py"))
T = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(T)

G = "group/cwl-grp-jangyongyeong.json"
OWNER = "Chosen during review (owner: proceed per Claude's recommendations)."


def web(source_id, locator, quote):
    return {"source_id": source_id, "locator": locator, "locator_type": "section", "quote_original": quote,
            "quote_rights": {"content_layer": "secondary_text", "excerpt_chars": len(quote)}, "read_method": "full_text",
            "supports": "supports", "accessed": T.DAY}


def c017():
    s = "src-urihistory-jangyongyeong"
    return [web(s, "장용영의 첫 출발, 장용위", "이러한 장용위는 장용영(壯勇營)의 시초가 되었으며, 이후 지속적인 병력 충원을 거쳐 1788년(정조 12) 장용영으로 바뀌었다."),
            web(s, "정조의 친위부대, 장용영", "용호영은 1791년(정조 15)에 기존의 7번(番)에서 6번으로 줄이며 감원한 100명은 장용영으로 이속하였다."),
            web(s, "정조의 친위부대, 장용영", "호위청은 1793년(정조 17)에 장용영으로 이속되었고")]


def c018():
    s = "src-urihistory-gunjugwon"
    return [web(s, "장용영과 군주권 강화", "장용영은 처음부터 군사권의 일원화를 표방하지는 않았다."),
            web(s, "장용영과 군주권 강화", "이는 또한 5군영 규모의 점차적인 축소와 병행되고 있기도 했다. 드러나지 않도록 점진적으로 군사권의 일원화를 도모했던 것이다.")]


def c019():
    q = lambda t: T.sillok("wva_11701012_002", t, "")
    out = [q("改號水原府爲華城, 御筆揭額于壯南軒。"), q("陞府使爲留守, 兼壯勇外使、行宮整理使, 置判官一員佐之。"),
           q("改壯勇營兵房爲壯勇使, 置都提擧")]
    glosses = ["수원부의 이름을 화성으로 고치고 어필로 장남헌에 편액을 걸다", "부사를 유수로 올려 장용외사·행궁정리사를 겸하게 하고 판관 1명을 두어 돕게 하다",
               "장용영 병방을 장용사로 고치고 도제거를 두다"]
    for o, g in zip(out, glosses):
        o["quote_translation"] = g
    return out


T.CORRECTIONS = [
    (G, "c003", "c017", None,
     "우리역사넷에 따르면 장용위는 지속적인 병력 충원을 거쳐 1788년(정조 12) 장용영으로 바뀌었다. 오군영 등의 병력 이속은 그 뒤로도 이어져, "
     "용호영은 1791년 감원한 100명을 장용영으로 이속했고 호위청은 1793년 장용영으로 이속되었다.",
     c017, "1788/1793", None,
     "c003 said the 1788 renaming and the troop transfers happened together. The 우리역사넷 page (read in full) dates the renaming to 1788 and "
     "the transfers separately (용호영 1791, 호위청 1793), so the claim is restated and upgraded from a model-summary reading to a full-text one. " + OWNER),
    (G, "c010", "c018", None,
     "우리역사넷(신편 한국사)은 장용영이 처음부터 군사권의 일원화를 표방하지는 않았다고 하면서, 5군영 규모의 점차적인 축소와 병행되었다고 보고 "
     "'드러나지 않도록 점진적으로 군사권의 일원화를 도모했던 것'이라고 평가한다.",
     c018, "1785/1793",
     "Evaluation by the cited author in 신편 한국사 (as reproduced on 우리역사넷), read in full on 2026-12-07; it is the author's assessment, not the "
     "project's finding. It replaces a snippet-only reading.",
     "c010 rested on a search-result snippet and the page had not been read. The page was read in full on 2026-12-07 and the claim now states the "
     "author's assessment as the page words it. " + OWNER),
    (G, "c012", "c019", None,
     "1793년 1월 12일(양력 1793-02-22) 수원부의 이름을 화성으로 고치고, 부사를 유수로 올려 장용외사와 행궁정리사를 겸하게 하고 판관 1명을 두어 "
     "돕게 했다. 같은 날 장용영 병방을 장용사로 고치고 도제거를 두었다.",
     c019, "1793-02-22",
     "Interpretation, not in the article: these changes of 1793-02-22 are the start of the 화성 외영 / 한성 내영 arrangement. The 원문 here names "
     "the 장용외사 and 장용사 posts but never calls it that (it also says the 호위대장's office was merged and attached, a clause left out here because its direction is easy to misread); the 1월 25일 절목 in c013 shows the 내외영 arrangement a few days later.",
     "c012 ended with 'this is the start of the 외영/내영 system', which the article does not say, and left out that the 유수 also held 행궁정리사 "
     "with a 판관 added. The new claim states only what the 원문 says. " + OWNER),
]
T.SUMMARY_TEXT = {
    G: "정조의 친위 군영. 실록 연혁 기사로는 1782년 30명의 번에서 시작해 1785년 장용위가 되었다(c011). 1793년 수원부가 화성이 되며 유수가 장용외사를 "
       "겸하고 병방이 장용사가 되었으며(c019), 같은 달 절목이 외영의 병력을 정했다(c013). 조정은 외영의 목적을 현륭원 호위라 했다(c014). 1802년 혁파(c015)."}
T.MISCONCEPTION_WHY = {}
GRADES = {"c017": "B", "c018": "B", "c019": "A"}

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
            new["evidence_grade"] = GRADES[new["claim_id"]]
        return out
    T.build_claims = build
    T.apply(cache)
