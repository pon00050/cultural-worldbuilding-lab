"""Owner-chosen fix for geojunggi c001 and c003 (review walk-through, record 2, 2026-12-07).

Run:  python -B -I dossier/tools/apply_geojunggi_qualifiers_2026-12-07.py <cache_dir>

The two claims carried the qualifier 1792/1796, which the cited EncyKorea entry does not state; the same issue was fixed for c002
(now c005) earlier in the run. The owner chose to correct both to 정조's reign, 1776/1800. Each correction is a NEW draft claim that
supersedes the old one and keeps its statement and citation unchanged; the old claim is marked superseded, never edited.
It reuses the machinery of apply_triage_corrections_2026-12-07.py: quote re-found in the fetched page, a check by claude-opus-5-5
(the drafter is claude-sonnet-5-5), and nothing written unless the verdict is 'supported'. Idempotent.
"""
import importlib.util
import sys
from pathlib import Path

_spec = importlib.util.spec_from_file_location("triage", Path(__file__).with_name("apply_triage_corrections_2026-12-07.py"))
T = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(T)

G = "concept/cwl-con-geojunggi.json"
REASON = ("The qualifier gave 1792/1796, but the cited EncyKorea entry states no years (it says only that the 거중기 was used in 정조's "
          "time). The new claim keeps the statement and the citation and states the period the source gives. Chosen by the owner "
          "during review.")
# (record, old id, new id, field, statement, citations, qualifiers.when, reasoning, reason): None keeps the old value
T.CORRECTIONS = [
    (G, "c001", "c006", None, None, None, "1776/1800", None, REASON),
    (G, "c003", "c007", None, None, None, "1776/1800", None, REASON),
]
T.SUMMARY_TEXT = {
    G: "도르래로 무거운 물체를 드는 기구로, 정조 때 수원성곽을 쌓는 데 쓰였고 정약용의 『기중도설』에 그림이 있다(c006, c005). 서양 기계서의 영향은 "
       "추정이다(c007). 실록에는 이름이 나오지 않는다(c004).",
}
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
    T.apply(cache)
