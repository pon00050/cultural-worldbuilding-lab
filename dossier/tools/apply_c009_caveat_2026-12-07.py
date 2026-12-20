"""Owner-chosen fix for hung-seungha c009 (review walk-through, record 4, 2026-12-07): put the compilation caveat in the claim.

Run:  python -B -I dossier/tools/apply_c009_caveat_2026-12-07.py <cache_dir>

c009 (고종 1919 and 순종 1926 recorded with 薨) carried the caveat that the 고종·순종실록 were compiled under the 이왕직 in the Japanese
colonial period only in its `reasoning`, backed by a project note, not by a source. This adds the source (EncyKorea's 순종실록 entry,
read 2026-12-07) to the registry, then a NEW draft claim (c014) that supersedes c009 and states the caveat with that citation.
Grade B, not A: the caveat rests on a secondary source. Checked by claude-opus-5-5 (the drafter is claude-sonnet-5-5); written only if
the verdict is 'supported'. Idempotent.
"""
import importlib.util
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
_spec = importlib.util.spec_from_file_location("triage", Path(__file__).with_name("apply_triage_corrections_2026-12-07.py"))
T = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(T)

H = "concept/cwl-con-hung-seungha.json"
SRC_ID = "src-encykorea-sunjong-sillok"
SRC = {
    "schema_version": "2.0.0", "source_id": SRC_ID, "title": "순종실록(純宗實錄)", "source_type": "secondary", "language": ["ko"],
    "url": "https://encykorea.aks.ac.kr/Article/E0031948", "archived_url": None, "author": "이원순", "date": "1995",
    "publisher_or_holder": "한국학중앙연구원, 한국민족문화대백과사전", "source_db": "encykorea", "source_record_id": "E0031948",
    "rights": [{
        "content_layer": "secondary_text", "rights_basis": "institution_terms", "kogl_type": None, "republish_mode": "excerpt",
        "attribution_text": "[출처 : 순종실록 - 한국민족문화대백과사전]", "rights_evidence": "V",
        "note": "Same institution terms as the other EncyKorea entries in this registry (src-encykorea-geojunggi): no KOGL type is attached to entry "
                "text; AKS grants free use under 저작권법 §24-2 only for entries in which it holds all economic rights; commercial use and "
                "derivatives are not addressed. The entry was read in full on 2026-12-07 (last revised 2023-02-07); the terms page was last "
                "read on 2026-12-04.",
        "terms_url": "https://encykorea.aks.ac.kr/Guide/ContentUse", "terms_checked_on": "2026-12-04", "commercial_ok": "ask"}],
    "registry_provenance": {"run_id": "20261207-c009-caveat", "created_at": "2026-12-07T13:00:00+09:00", "ported_from": None},
}
Q1 = "이 실록은 『고종실록』과 함께 1927년 4월 1일부터 1935년 3월 31일까지 만 8년에 걸쳐 이왕직(李王職)의 주관하에 편찬, 간행되었다."
Q2 = "이 실록은 일제강점기에 일본인들의 간여하에 이루어진 것이기 때문에 사실이 왜곡되었을 위험이 있다."
Q3 = "『순종실록』 부록은 일제에 의한 한반도 강점 이후인 일제강점기의 황실과 이왕직을 중심으로 조선왕조 멸망 후의 기사이기에 엄밀한 의미에서는 실록이라 할 수 없다."


def web(locator, quote):
    return {"source_id": SRC_ID, "locator": locator, "locator_type": "encykorea_section", "quote_original": quote,
            "quote_rights": {"content_layer": "secondary_text", "excerpt_chars": len(quote)}, "read_method": "full_text",
            "supports": "supports", "accessed": T.DAY}


STATEMENT = ("고종(1919년 1월 21일)과 순종(1926년 4월 25일)의 죽음은 순종실록부록의 날짜 기사에서 '薨'으로 적혔고, 고종의 애책문에는 '昇遐'가 "
             "쓰였다. 한국민족문화대백과사전은 고종실록과 순종실록이 1927년 4월부터 1935년 3월까지 이왕직의 주관으로 편찬되었다고 적고, "
             "순종실록은 일제강점기에 일본인이 간여해 '사실이 왜곡되었을 위험이 있다'고 하며, 그 부록은 조선왕조 멸망 후의 기사이므로 "
             "'엄밀한 의미에서는 실록이라 할 수 없다'고 한다.")
REASONING = ("Interpretation, not in the sources: the 薨 in these death entries should be read in the colonial-period compilation context, and "
             "the 昇遐 in the 애책문 is a ritual text, not the compilers' own narrative formula. The caveat comes from one EncyKorea entry "
             "(이원순, 1995), and the distortion warning is about the 순종실록 entry only, so the claim is graded B, not A.")
REASON = ("c009's compilation caveat was only in its reasoning and rested on a project note, not a source. The new claim cites EncyKorea's "
          "순종실록 entry for it, states it in the claim, and is graded B because the caveat is secondary. Chosen by the owner during review.")
T.CORRECTIONS = [(H, "c009", "c014", None, STATEMENT, None, "1919/1926", REASONING, REASON)]
T.SUMMARY_TEXT = {}
T.MISCONCEPTION_WHY = {}


def citations():
    old = next(c for c in json.loads((T.RECORDS / H).read_text(encoding="utf-8"))["claims"] if c["claim_id"] == "c009")
    out = []
    for ci in old["citations"]:
        n = json.loads(json.dumps(ci))
        n["accessed"] = T.DAY
        out.append(n)
    return out + [web("편찬/발간 경위", Q1), web("의의와 평가", Q2), web("의의와 평가", Q3)]


T.CORRECTIONS = [(H, "c009", "c014", None, STATEMENT, citations, "1919/1926", REASONING, REASON)]

if __name__ == "__main__":
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    cache = Path(sys.argv[1])
    f = ROOT / "schema" / "sources" / f"{SRC_ID}.json"
    if not f.exists():
        f.write_text(json.dumps(SRC, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        print("source registered:", f.name)
    failed = T.fetch(cache)
    if failed:
        sys.exit(f"fetch failed: {failed}")
    if T.check(cache):
        sys.exit("a quote was not found")
    # the new claim is graded B (the caveat is secondary): override the old grade before applying
    _build = T.build_claims

    def build():
        out = _build()
        for rec, old_id, new in out:
            new["evidence_grade"] = "B"
        return out
    T.build_claims = build
    T.apply(cache)
