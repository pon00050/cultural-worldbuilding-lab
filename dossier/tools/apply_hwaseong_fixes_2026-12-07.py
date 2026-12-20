"""Corrections for hwaseong-seongyeok c002, c003, c004, c006 and c009 (review of record 8, 2026-12-07; owner: proceed per Claude's recommendations).

Run:  python -B -I dossier/tools/apply_hwaseong_fixes_2026-12-07.py <cache_dir> <kim_page_png>

The 2026-12-05 independent check flagged all five as 'partly supported'; each objection was confirmed against the source:
- c002: "성을 쌓기 1년 전에 고을 이름이 먼저 바뀌었다" is not in the article (the start date is itself disputed, c004). Dropped; 判官 added.
- c003 (the owner's judgment item): the 1794-01-15 article has 名此城曰華城 but the king also says he had explained 華城・柳川 to the 領府事 the
  day before (昨以華城、柳川之義, 已有諭及於領府事者). "Named it on this day" is not supported; the claim now states both sentences.
- c004: "실록에는 착공이나 개기 기사가 없다" is not in either cited source. Dropped.
- c006: "실록은 이 날을 '완공'이라 부르지 않는다" cannot be shown by one article. Dropped; m001's text now rests on c014, c005 and c001.
- c009: rested on a relayed note. Kim 2009 (KoreaScience PDF; the Korean text does not machine-extract) was rendered and read page 2 as an image on
  2026-12-07. The paper prints the 실입 total as "804.963냥" (a period), the 부편3 cost as 약 55,734냥 and the sum as 약 860,679냥, which do not add
  up (804,963 + 55,734 = 860,697). The new claim quotes the paper as printed and states the mismatch. Opus checks it against the page image.
Each is a NEW draft claim that supersedes the old one; the old is marked superseded, never edited. Checked by claude-opus-5-5 (the drafter is
claude-sonnet-5-5); written only if every verdict is 'supported'. Idempotent.
"""
import base64
import importlib.util
import json
import sys
from pathlib import Path

_spec = importlib.util.spec_from_file_location("triage", Path(__file__).with_name("apply_triage_corrections_2026-12-07.py"))
T = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(T)
VC = T.VC

W = "event/cwl-evt-hwaseong-seongyeok.json"
KIM = "src-kim-2009-hwaseong-materials"
OWNER = "Chosen during review (owner: proceed per Claude's recommendations)."
KIM_QUOTES = [
    "화성성역을 처음 시작할 때 세운 예산은 831,705냥이고 뒤에 추가된 예산은 41,812냥으로서 도합 873,517냥에 이른다.",
    "이러한 실입의 총계는 약 804.963냥으로 예산보다 지출이 다소 작은 것으로 나타났다.",
    "그러나 부편3에 행궁, 공해, 단묘, 정자와 보의 건설에 투입된 비용이 따로 기록되어있는데, 그 금액이 약 55,734냥이다.",
    "따라서 실입비용과 이 비용을 합하면 약 860,679냥 정도가 소요된 것이다.",
]


def kim_cites():
    return [{"source_id": KIM, "locator": "§2.2 화성성역의 개황, p.184", "locator_type": "page", "quote_original": q,
             "quote_rights": {"content_layer": "secondary_text", "excerpt_chars": len(q)}, "read_method": "ocr", "supports": "supports",
             "accessed": T.DAY} for q in KIM_QUOTES]


def sil(loc, quote, gloss):
    return T.sillok(loc, quote, gloss)


def c011():
    return [sil("wva_11701012_002", "改號水原府爲華城, 御筆揭額于壯南軒。", "수원부의 이름을 화성으로 고치고 어필로 장남헌에 편액을 걸다"),
            sil("wva_11701012_002", "陞府使爲留守, 兼壯勇外使、行宮整理使, 置判官一員佐之。", "부사를 유수로 올려 장용외사·행궁정리사를 겸하게 하고 판관 1명을 두어 돕게 하다")]


def c012():
    return [sil("wva_11801015_001", "仍登八達山, 周覽築城基址。", "이어 팔달산에 올라 성 쌓을 터를 두루 살폈다"),
            sil("wva_11801015_001", "取華人祝聖之意, 名此城曰華城, 花與華通。", "화인이 성인을 축원하는 뜻을 취해 이 성을 화성이라 이름하니, 花와 華는 통한다"),
            sil("wva_11801015_001", "昨以華城、柳川之義, 已有諭及於領府事者", "어제 화성·유천의 뜻으로 이미 영부사에게 일러 둔 바가 있는데")]


CORR = [
    (W, "c002", "c011", None,
     "1793년 1월 12일(양력 1793-02-22) 수원부의 이름을 화성(華城)으로 바꾸고, 부사를 유수로 올려 장용외사와 행궁정리사를 겸하게 하고 판관 1명을 "
     "두어 돕게 했다.",
     c011, "1793-02-22",
     "Interpretation, not in the article: the town was renamed before the wall was built. The article says nothing about when the wall began (the start "
     "date itself is disputed, c004).",
     "c002 added 'the name changed one year before the wall was built', which the article does not say, and left out the 판관. The new claim states "
     "what the 원문 says. " + OWNER),
    (W, "c003", "c012", None,
     "1794년 1월 15일(양력 1794-02-14) 정조는 팔달산에 올라 성 쌓을 터를 두루 살폈다. 같은 기사에서 정조는 '華人이 성인을 축원하는 뜻을 취해 이 성을 "
     "華城이라 이름한다(花與華通)'고 말하면서, '어제 華城·柳川의 뜻을 이미 領府事에게 일러 두었다'고도 말한다.",
     c012, "1794-02-14",
     "Interpretation, not stated: the name was already settled before 1794-01-15, so this article does not date the naming. The article gives the "
     "king's explanation of the name and says he had told the 領府事 the day before.",
     "c003 said the king 'named the fortress 華城 on this day', but the same article has him say he had explained 華城 and 柳川 to the 領府事 the day "
     "before. The new claim states both sentences and does not date the naming. " + OWNER),
    (W, "c004", "c013", None,
     "공사 시작일은 자료마다 다르다. 실록위키는 1794년 2월 28일 착공으로 쓰고, 한국민족문화대백과(화성성역의궤 항목)는 1794년 1월부터로 쓴다.",
     None, "1794", None,
     "c004 ended with 'the 실록 has no 착공 or 開基 article', which neither cited source says (실록위키 only lists a few related articles). The new "
     "claim keeps the two sources' dates. " + OWNER),
    (W, "c006", "c014", None,
     "1796년 9월 10일(양력 1796-10-10) 화성 성역의 상전(賞典)을 베풀어 총리대신 채제공 등에게 상을 주었다.",
     None, "1796-10-10", None,
     "c006 ended with 'the 실록 does not call this day 완공', which one article cannot show. The new claim keeps what the article reports. m001's "
     "text now rests on c014, c005 and c001. " + OWNER),
    (W, "c009", "c015", None,
     "김균태(2009)는 화성성역의궤에 근거해 처음 세운 예산이 831,705냥, 추가된 예산이 41,812냥으로 도합 873,517냥이라고 쓰고, 실제 지출인 '실입'의 "
     "총계는 약 '804.963냥'(원문 표기)이라 하며, 부편3에 따로 기록된 비용이 약 55,734냥이고 이를 합하면 약 860,679냥이라고 쓴다.",
     kim_cites, "1796",
     "Interpretation, not stated in the paper: the figure printed '804.963' is read as 804,963 냥 (a period for a thousands separator). 804,963 + "
     "55,734 = 860,697, not the paper's 860,679, so the paper's three figures differ by 18 냥 (a misprint in one of them). The paper is a secondary "
     "source relaying the 의궤; the 財用/實入 tables themselves are not read (gap g002).",
     "c009 rested on a relayed note and gave 804,963 and 860,679 as if they agreed. Kim 2009 was read directly (page image, 2026-12-07): it prints "
     "'804.963', and its figures do not add up (804,963 + 55,734 = 860,697, not 860,679). The new claim quotes the paper as printed. " + OWNER),
]
T.SUMMARY_TEXT = {
    W: "1793년 수원부가 화성으로 개명되고(c011), 1794년 1월 15일 정조는 팔달산에서 성 터를 살피며 성 이름 華城의 뜻을 설명했는데 그 뜻은 전날 이미 영부사에게 "
       "일러 두었다고 했다(c012). 착공일은 자료마다 다르다(c013). 1796년 8월 일꾼 위로(c005), 9월 10일 상전(c014), 11월 9일 의궤 원고 완성(c007). 정조는 비용을 "
       "'거의 80만'이라 했고(c008), 김균태(2009)는 예산 873,517냥, 실입 약 804.963냥(원문 표기), 부편3 약 55,734냥을 전한다(c015)."}
T.MISCONCEPTION_WHY = {
    (W, "m001"): "The 실록 article of 9월 10일 reports the 賞典 (awards) (c014); the builders were feasted on 8월 18일 (c005); and on 10월 22일 the king says the "
                 "화성 성역 was completed 'in three years' (c001). EncyKorea ends the works in 8월. Reading '완공일' as the awards day is a later label "
                 "(interpretation).",
    (W, "m002"): "873,517냥 is the budget (c015). Kim 2009 reports actual spending (실입) of about '804.963냥' as printed, plus about 55,734냥 for 부편3, "
                 "and the king himself said 'nearly 80만' (c008). Kim's own three figures differ by 18냥 (804,963 + 55,734 = 860,697, not 860,679).",
}


def vision_check(client, png, claim):
    img = base64.b64encode(Path(png).read_bytes()).decode()
    parts = [f"CLAIM (field: {claim['field']}):\n{claim['statement']}"]
    for n, ci in enumerate(claim["citations"], 1):
        parts.append(f"CITATION {n} (read as {ci['read_method']}): quoted span: {ci['quote_original']}")
    parts.append("The source is the attached image: page 184 of 한국건축시공학회 논문집 9(6), 2009 (김균태, 화성성역의궤 조달 연구), §2.2. Read the Korean "
                 "text in the image. Check every number exactly as printed, including the punctuation of '804.963'.")
    with client.beta.messages.stream(model=VC.VERIFIER, max_tokens=48000, system=VC.VERIFY_SYSTEM,
                                     messages=[{"role": "user", "content": [
                                         {"type": "image", "source": {"type": "base64", "media_type": "image/png", "data": img}},
                                         {"type": "text", "text": "\n\n".join(parts)}]}],
                                     betas=["server-side-fallback-2026-07-01"], extra_body={"fallbacks": "default"},
                                     output_config={"effort": "high", "format": {"type": "json_schema", "schema": VC.VERDICT_SCHEMA}}) as s:
        r = s.get_final_message()
    if r.stop_reason != "end_turn":
        raise RuntimeError(f"stop_reason {r.stop_reason}")
    d = json.loads(next(b.text for b in r.content if b.type == "text"))
    d["usage"] = {"input": r.usage.input_tokens, "output": r.usage.output_tokens}
    d["served_by"] = r.model
    return d


if __name__ == "__main__":
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    cache, png = Path(sys.argv[1]), sys.argv[2]
    text_corr = [c for c in CORR if c[2] != "c015"]
    T.CORRECTIONS = text_corr
    failed = T.fetch(cache)
    if failed:
        sys.exit(f"fetch failed: {failed}")
    if T.check(cache):
        sys.exit("a quote was not found")
    # c015: the PDF's Korean does not machine-extract, so Opus is shown the page image; quotes were transcribed from that image
    T.CORRECTIONS = CORR
    out = T.OUT / "cwl-evt-hwaseong-seongyeok_c015.json"
    if not out.exists():
        import anthropic
        claim = next(n for r, o, n in T.build_claims() if n["claim_id"] == "c015")
        res = vision_check(anthropic.Anthropic(api_key=VC.api_key(), max_retries=4), png, claim)
        out.write_text(json.dumps({"ref": "cwl-evt-hwaseong-seongyeok#c015", "statement": claim["statement"], "checked_against": "page image (p.184)", **res},
                                  ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        print("cwl-evt-hwaseong-seongyeok#c015", res["verdict"], [p["type"] for p in res["problems"]], flush=True)
    kf = cache / f"web_{KIM}.json"
    kf.write_text(json.dumps({"url": "https://koreascience.kr/article/JAKO200919038644037.pdf",
                              "text": "(transcribed by Claude from a rendered image of page 184; not machine-extracted) " + " ".join(KIM_QUOTES)},
                             ensure_ascii=False), encoding="utf-8")
    _build = T.build_claims

    def build():
        o = _build()
        for rec, old_id, new in o:
            if new["claim_id"] == "c015":
                new["evidence_grade"] = "B"
                new["verification"]["independent_of"]["note"] += (" The source is a PDF whose Korean text does not machine-extract: the quotes were "
                                                                  "transcribed from a rendered image of page 184, and the Opus check was given that page image.")
        return o
    T.build_claims = build
    T.apply(cache)
