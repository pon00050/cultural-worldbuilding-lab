"""Corrections for myeollyugwan c001, c004, c005 and c008 (review of record 7, 2026-12-07; owner: proceed per Claude's recommendations).

Run:  python -B -I dossier/tools/apply_myeollyugwan_fixes_2026-12-07.py <cache_dir>

The 2026-12-05 independent check found, and the pages (re-read in full on 2026-12-07) confirm:
- c001: the claim's period began in 1392, but EncyKorea says the 면복 was worn from 1403 (태종 3).
- c008: the 1907/1910 qualifier is not in the 실록위키 passage, which gives no year for the photograph.
- c004 and c005 (the 『대한예전』 forms; its 세자 8류 sentence is dropped because it is a kingdom-period fact) rest on EncyKorea and 실록위키 only; the 고종실록 enthronement entry gives
  十二章袞冕 and no 류 count (c009, c010). They are restated as what those sources say, with the 대한예전 passages they quote.
Each correction is a NEW draft claim that supersedes the old one; the old is marked superseded, never edited. Checked by claude-opus-5-5
(the drafter is claude-sonnet-5-5); written only if every verdict is 'supported'. Idempotent.
"""
import importlib.util
import sys
from pathlib import Path

_spec = importlib.util.spec_from_file_location("triage", Path(__file__).with_name("apply_triage_corrections_2026-12-07.py"))
T = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(T)

M = "concept/cwl-con-myeollyugwan.json"
EK, SW = "src-encykorea-myeollyugwan", "src-sillokwiki-myeollyugwan"
OWNER = "Chosen during review (owner: proceed per Claude's recommendations)."


def web(sid, locator, quote):
    return {"source_id": sid, "locator": locator, "locator_type": "encykorea_section" if sid == EK else "section", "quote_original": quote,
            "quote_rights": {"content_layer": "secondary_text", "excerpt_chars": len(quote)}, "read_method": "full_text",
            "supports": "supports", "accessed": T.DAY}


def c012():
    return [web(EK, "내용", "조선시대에는 1403년(태종 3)에 명나라에서 왕의 면복을 가져온 이후 한말까지 착용하였다."),
            web(EK, "내용", "면류(冕旒)는 9류로서 앞뒤 18류인데 유마다 주(朱)·백·창(蒼)·황·흑의 5채옥을 차례로 꿰었다.")]


def c013():
    return [web(EK, "내용", "1897년 고종이 황제로 즉위하면서, 면류관도 천자의 면류관인 12류면으로 바뀌었다."),
            web(EK, "내용", "앞뒤에는 황·적·청·백·흑·홍·녹의 7채옥주를 꿴 12류가 있다.")]


def span(sid, start, end):
    """Slice a quote out of the cached page so it is verbatim, including any compatibility-variant characters the page uses."""
    import json
    t = json.loads((Path(sys.argv[1]) / f"web_{sid}.json").read_text(encoding="utf-8"))["text"]
    i = t.index(start)
    return t[i:t.index(end, i) + len(end)]


def c014():
    return [web(SW, "개설", span(SW, "대한제국 시기에 면류관 제도는", "구류면을 사용하였다."))]


def c015():
    return [web(SW, "형태", "현재 면류관 유물은 남아 있지 않으나, 순종의 황제용 면복을 입은 사진에서 12류면을 사용하고 있는 모습을 확인할 수 있으며")]


T.CORRECTIONS = [
    (M, "c001", "c012", None,
     "한국민족문화대백과는 조선시대에 1403년(태종 3) 명나라에서 왕의 면복을 가져온 이후 한말까지 착용했다고 쓰고, 면류(冕旒)는 9류로서 앞뒤 18류이며 "
     "유마다 주·백·창·황·흑의 5채옥을 차례로 꿰었다고 설명한다.",
     c012, "1403", None,
     "c001's period began in 1392, but the EncyKorea entry says the 면복 was worn from 1403 (태종 3). The new claim attributes the statement to the "
     "encyclopedia, starts the period at 1403 and adds the sentence that gives the date. " + OWNER),
    (M, "c004", "c013", None,
     "한국민족문화대백과는 1897년 고종이 황제로 즉위하면서 면류관도 천자의 면류관인 12류면으로 바뀌었다고 쓰고, 『대한예전』 제복도설에서 황제의 "
     "면류에 7채옥주를 꿴 12류가 있다고 한다고 전한다.",
     c013, "1897",
     "Interpretation, not in these quotes: the 12류 here rests on the encyclopedia and on the 『대한예전』 as the encyclopedia quotes it. The 고종실록 "
     "enthronement entry gives 十二章袞冕 and no 류 count, and 十二旒 does not occur in the 고종·순종실록 (c009, c010).",
     "c004 stated the 12류 change as fact while resting on EncyKorea alone; the 실록 does not confirm the count (c009, c010). The new claim states it as "
     "what the encyclopedia says, with the 『대한예전』 passage it quotes. " + OWNER),
    (M, "c005", "c014", None,
     "실록위키는 1898년(광무 2) 편찬된 『대한예전』에서 대한제국의 황제는 12류 7채 12옥의 십이류면을, 황태자는 9류 5채 9옥의 구류면을 사용했다고 쓴다.",
     c014, "1898", None,
     "c005 stated the 『대한예전』 forms as fact while resting on 실록위키 and EncyKorea only, and put a kingdom-period fact (the 세자's 8류) in an "
     "empire-period claim (the validator's POLITY rule rejects that mix). The new claim states what 실록위키 says about the 1898 forms and drops "
     "the 세자 sentence, which the summary never used. " + OWNER),
    (M, "c008", "c015", None,
     "실록위키는 현재 면류관 유물은 남아 있지 않으나 순종의 황제용 면복을 입은 사진에서 12류면을 확인할 수 있다고 쓴다.",
     c015, None, None,
     "c008's qualifier gave 1907/1910, years the 실록위키 passage does not state for the photograph, and it presented a wiki statement as fact. "
     "The new claim attributes it to 실록위키 and carries no period. " + OWNER),
]
T.SUMMARY_TEXT = {
    M: "조선 국왕은 명의 사여 제도에 따른 9류 면류관을 썼고(c012, c002, c011) 이는 1720년에도 확인된다(c003). 한국민족문화대백과와 실록위키에 따르면 "
       "1897년 대한제국 선포로 황제는 12류, 황태자는 9류가 되었다(c013, c014). 실록(태조–철종)에 十二旒는 없다(c006)."}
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
            if new["claim_id"] == "c015":  # the source states no year for the photograph
                new["qualifiers"].pop("when", None)
        return out
    T.build_claims = build
    T.apply(cache)
