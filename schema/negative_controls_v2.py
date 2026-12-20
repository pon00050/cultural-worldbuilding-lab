"""Negative and positive controls for schema v2 + validate.py.

Run:  python -I schema/negative_controls_v2.py

Each negative control breaks ONE thing in a copy of the ported examples (schema/examples/ plus the
registry schema/sources/) and must be rejected WITH the expected error code; a rejection for some
other reason counts as a wrong result, because it would hide a rule that does not fire. Each positive
control must be accepted with zero errors. One line per case; exit 1 if any control misbehaves.
The fixtures below are test inputs only, never data.
"""
import copy
import importlib.util
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("cwl_validate", HERE / "validate.py")
V = importlib.util.module_from_spec(spec)
spec.loader.exec_module(V)

VALIDATORS = V.load_schemas()
SOURCES = [(str(p), json.loads(p.read_text(encoding="utf-8"))) for p in sorted((HERE / "sources").glob("*.json"))]
RECORDS = {json.loads(p.read_text(encoding="utf-8"))["record_id"]: (str(p), json.loads(p.read_text(encoding="utf-8")))
           for p in sorted((HERE / "examples").glob("*.json"))}
HOPAE, EVT, PER, GRP = "cwl-con-hopae", "cwl-evt-eulmyo-wonhaeng", "cwl-per-jeong-yakyong", "cwl-grp-jangyongyeong"


def claim(rec, cid):
    return next(c for c in rec["claims"] if c["claim_id"] == cid)


def run(record_id=None, mutate=None, source_id=None, mutate_source=None):
    recs = {k: (n, copy.deepcopy(r)) for k, (n, r) in RECORDS.items()}
    srcs = [(n, copy.deepcopy(s)) for n, s in SOURCES]
    if mutate:
        mutate(recs[record_id][1])
    if mutate_source:
        for n, s in srcs:
            if s["source_id"] == source_id:
                mutate_source(s)
    return V.validate_bundle(list(recs.values()), srcs, validators=VALIDATORS)


# ---------------------------------------------------------------- mutations
def placeholder_reasoning(r):            # fill-test known-bad 1
    claim(r, "c008")["reasoning"] = "x"

def placeholder_rank_reason(r):          # fill-test known-bad 1b
    claim(r, "c001")["rank_reason"] = "x"

def high_conf_grade_c(r):                # fill-test known-bad 2
    claim(r, "c001")["confidence"] = "high"

def lunar_as_gregorian(r):               # fill-test known-bad 3: 6월 18일 written straight into EDTF
    q = claim(r, "c011")["qualifiers"]
    q.pop("when_original")
    q["when"] = "1795-06-18"

def grade_a_model_summary(r):            # fill-test known-bad 4
    claim(r, "c001")["evidence_grade"] = "A"

def fiction_claim(r):                    # fill-test known-bad 5 / v1 fiction fence
    claim(r, "c001")["status"] = "fiction"

def dropped_leap_flag(r):                # B9 trap: 윤2-13 converted as plain 2-13 -> 1795-03-03 (30 days off)
    c = claim(r, "c010")
    o = c["qualifiers"]["when_original"]["start"]
    o["leap_month"] = False
    o["conversion"]["gregorian"] = "1795-03-03"
    o["conversion"]["ganji_returned"] = "을축(乙丑)"
    c["qualifiers"]["when"] = "1795-03-03"

def lunar_without_ganji(r):
    claim(r, "c011")["qualifiers"]["when_original"]["start"].pop("day_ganji")

def lunar_month_as_gregorian_month(r):   # v1 hopae c011 stored 1677-04/1685-01
    claim(r, "c011")["qualifiers"]["when"] = "1677-04/1685-01"

def unknown_source(r):
    claim(r, "c002")["citations"][0]["source_id"] = "src-encykorea-does-not-exist"

def summary_unknown_claim(r):
    r["summary"]["based_on_claims"].append("c099")

def duplicate_claim_id(r):
    r["claims"].append(copy.deepcopy(r["claims"][0]))

def kind_prefix_mismatch(r):
    r["record_id"] = "cwl-evt-jangyongyeong"

def physical_field_on_event(r):
    claim(r, "c002")["field"] = "physical.material"

def wb_grade_inflated(r):                # adversarial review risk 8
    next(w for w in r["worldbuilding"] if w["item_id"] == "w002")["inherited_grade"] = "B"

def excerpt_over_cap(r):
    ct = claim(r, "c011")["citations"][0]
    ct["quote_original"] = ct["quote_original"] * 3
    ct["quote_rights"]["excerpt_chars"] = len(ct["quote_original"])

def excerpt_count_wrong(r):
    claim(r, "c011")["citations"][0]["quote_rights"]["excerpt_chars"] = 5

def quote_layer_missing(r):
    claim(r, "c011")["citations"][0]["quote_rights"]["content_layer"] = "translation"

def null_without_valid_controls(r):
    att = claim(r, "c019")["attestation"]
    att["status"] = "not_attested_in_searched_corpus"
    att["search_log"][0]["hit_count"] = 0
    att["search_log"][0]["nonsense_control"]["hit_count"] = 3

def sillok_without_article_id(r):
    ct = claim(r, "c020")["citations"][0]
    ct["locator"] = "숙종실록 1년 11월 8일"
    ct["locator_type"] = "other"

def sillok_id_disagrees(r):
    claim(r, "c021")["qualifiers"]["when_original"]["start"]["month"] = 4

def supersede_target_live(r):
    claim(r, "c009")["review"]["status"] = "draft"

def summary_on_deprecated(r):
    r["summary"]["based_on_claims"].append("c004")

def grade_b_tertiary_full_text(r):
    c = claim(r, "c008")
    c["evidence_grade"] = "B"
    c["citations"][0]["read_method"] = "full_text"

def agent_verifies_itself(r):
    c = claim(r, "c001")
    c["verification"] = {"verifier_type": "agent", "verified_on": "2026-12-04", "run_id": c["provenance"]["run_id"],
                         "independent_of": {"extraction_run_id": c["provenance"]["run_id"], "used_different_source": False}}

def relayed_without_origin(r):
    claim(r, "c020")["citations"][0].pop("relayed_from")

def polity_mismatch(r):
    claim(r, "c025")["qualifiers"]["when"] = "1899"

def sillok_locator_leading_3(r):         # Q3: the widened form is 2xxxxxxx only; anything else stays rejected
    claim(r, "c020")["citations"][0]["locator"] = "wda_30002016_001"

def sillok_undated_id_as_date_anchor(r): # Q3: an undated 五禮/序例 id may be cited, never used to anchor a date
    claim(r, "c021")["qualifiers"]["when_original"]["start"]["sillok_article_id"] = "wda_20002016_001"

def controlled_on_grade_c(r):            # Q4: a controlled negative stays grade D
    c = claim(r, "c019")
    c["evidence_grade"] = "C"
    c["attestation"]["status"] = "not_attested_in_searched_corpus"
    c["attestation"]["search_log"][0]["hit_count"] = 0
    c["attestation"]["controlled"] = True

def controlled_on_attested(r):           # Q4: the flag marks an absence, not a presence
    c = claim(r, "c019")
    c["evidence_grade"] = "D"
    c["confidence"] = "low"
    c["attestation"]["status"] = "attested"
    c["attestation"]["controlled"] = True

def source_without_rights(s):
    s.pop("rights")


NEGATIVE = [
    ("placeholder reasoning 'x' (fill test)", PER, placeholder_reasoning, None, None, "SHORT_TEXT"),
    ("placeholder rank_reason 'x' on a normal claim (fill test)", GRP, placeholder_rank_reason, None, None, "SHORT_TEXT"),
    ("confidence high on grade C (fill test)", PER, high_conf_grade_c, None, None, "CONF_GRADE"),
    ("lunar 6-18 written as Gregorian EDTF, no date_original (fill test)", EVT, lunar_as_gregorian, None, None, "PRE1896_DATE"),
    ("grade A backed only by a model_summary citation (fill test)", GRP, grade_a_model_summary, None, None, "GRADE_READ"),
    ("fiction status in claims[] (fill test / v1 fence)", HOPAE, fiction_claim, None, None, "SCHEMA"),
    ("leap flag dropped: 윤2-13 converted as 2-13 (B9 trap)", EVT, dropped_leap_flag, None, None, "GANJI"),
    ("lunar day date without day_ganji", EVT, lunar_without_ganji, None, None, "LUNAR_DATE"),
    ("lunar months stored as Gregorian months (v1 c011)", HOPAE, lunar_month_as_gregorian_month, None, None, "PRE1896_DATE"),
    ("citation to a source not in the registry", HOPAE, unknown_source, None, None, "REF_SOURCE"),
    ("summary cites a claim that does not exist", GRP, summary_unknown_claim, None, None, "REF_CLAIM"),
    ("duplicate claim_id", GRP, duplicate_claim_id, None, None, "DUP_ID"),
    ("record_id kind code does not match kind", GRP, kind_prefix_mismatch, None, None, "KIND_PREFIX"),
    ("physical.* field on an event record", EVT, physical_field_on_event, None, None, "SCHEMA"),
    ("worldbuilding item claims a better grade than its claims", HOPAE, wb_grade_inflated, None, None, "WB_GRADE"),
    ("excerpt over the cap from a non-open layer", PER, excerpt_over_cap, None, None, "EXCERPT_CAP"),
    ("excerpt_chars does not match the quote", PER, excerpt_count_wrong, None, None, "EXCERPT_COUNT"),
    ("quote from a rights layer the source does not have", PER, quote_layer_missing, None, None, "QUOTE_LAYER"),
    ("negative attestation whose nonsense control returned hits", HOPAE, null_without_valid_controls, None, None, "NEG_ATTEST"),
    ("실록 citation without an article-id locator", HOPAE, sillok_without_article_id, None, None, "SILLOK_LOCATOR"),
    ("실록 article id disagrees with date_original month", HOPAE, sillok_id_disagrees, None, None, "SILLOK_ID_DATE"),
    ("supersedes a claim still marked draft", HOPAE, supersede_target_live, None, None, "SUPERSEDE"),
    ("summary rests on a deprecated claim", PER, summary_on_deprecated, None, None, "SUMMARY_DEPRECATED"),
    ("grade B from a full-text read of a TERTIARY source", PER, grade_b_tertiary_full_text, None, None, "GRADE_SOURCE_TYPE"),
    ("agent run verifies its own extraction", HOPAE, agent_verifies_itself, None, None, "VERIFY_SELF"),
    ("relayed quote without relayed_from", HOPAE, relayed_without_origin, None, None, "SCHEMA"),
    ("joseon_kingdom polity on an 1899 claim", HOPAE, polity_mismatch, None, None, "POLITY"),
    ("registry source without rights", None, None, "src-encykorea-hopae", source_without_rights, "SRC_SCHEMA"),
    ("실록 locator with a leading 3 (Q3 widening is 2xxxxxxx only)", HOPAE, sillok_locator_leading_3, None, None, "SILLOK_LOCATOR"),
    ("undated 五禮 id used to anchor a date_original (Q3)", HOPAE, sillok_undated_id_as_date_anchor, None, None, "SILLOK_ID_DATE"),
    ("controlled flag on a grade C claim (Q4)", HOPAE, controlled_on_grade_c, None, None, "CONTROLLED_GRADE"),
    ("controlled flag on an attested (non-negative) claim (Q4)", HOPAE, controlled_on_attested, None, None, "CONTROLLED_STATUS"),
]


# ---------------------------------------------------------------- positive fixtures
def fiction_wb_without_claims(r):        # v1 positive control: fiction may stand on nothing, graded D
    r["worldbuilding"].append({"item_id": "w099", "type": "plot_hook", "text": "TEST FIXTURE: an invented scene.",
                               "status": "fiction", "based_on_claims": [], "inherited_grade": "D"})

def grade_a_full_text_primary(r):        # A is reachable, but only through a full-text read of a primary source
    c = copy.deepcopy(claim(r, "c010"))
    c["claim_id"] = "c099"
    c["statement"] = "TEST FIXTURE: same content as c010, as if re-read from the bulk XML in full."
    c["evidence_grade"] = "A"
    c["confidence"] = "high"
    ct = c["citations"][0]
    ct["read_method"] = "full_text"
    ct.pop("relayed_from")
    c.pop("supersedes", None)
    r["claims"].append(c)

def valid_negative_result(r):            # a null with a validated instrument is allowed
    c = copy.deepcopy(claim(r, "c019"))
    c["claim_id"] = "c099"
    c["statement"] = "TEST FIXTURE: term not attested in the searched corpus."
    c.pop("supersedes")
    c.pop("corpus_counts")
    c["citations"] = c["citations"][:1]
    sl = c["attestation"]["search_log"][0]
    c["attestation"]["status"] = "not_attested_in_searched_corpus"
    sl["query"] = "TESTFIXTURE牌"
    sl["hit_count"] = 0
    r["claims"].append(c)

def sillok_undated_locator(r):           # Q3: the 五禮 序例 article can be cited as a locator
    claim(r, "c020")["citations"][0]["locator"] = "wda_20002016_001"

def controlled_negative_result(r):       # Q4: a measured absence with passing controls, grade D, flagged controlled
    valid_negative_result(r)
    c = r["claims"][-1]
    c["evidence_grade"] = "D"
    c["confidence"] = "low"
    c["reasoning"] = "TEST FIXTURE: measured absence; the known-answer control hit and the nonsense control returned nothing."
    c["attestation"]["controlled"] = True

POSITIVE = [
    ("the four ported examples, unchanged", None, None),
    ("fiction worldbuilding item with no claims, inherited_grade D", HOPAE, fiction_wb_without_claims),
    ("grade A + high confidence from a full-text read of the 실록", EVT, grade_a_full_text_primary),
    ("negative attestation with passing known-answer and nonsense controls", HOPAE, valid_negative_result),
    ("실록 citation of the undated 五禮 序例 article id (Q3)", HOPAE, sillok_undated_locator),
    ("controlled negative: grade D, flag set, controls passing (Q4)", HOPAE, controlled_negative_result),
]


def main():
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    wrong = 0
    n_rej = n_acc = 0
    for name, rid, mut, sid, smut, want in NEGATIVE:
        rep = run(rid, mut, sid, smut)
        codes = rep.codes()
        if not rep.errors:
            wrong += 1
            print(f"WRONG  accepted(!)              {name}")
        elif want not in codes:
            wrong += 1
            print(f"WRONG  rejected for other cause {name}  (wanted {want}, got {sorted(codes)})")
        else:
            n_rej += 1
            first = next(m for _, c, m in rep.errors if c == want)
            print(f"ok     rejected [{want}] {name}  -- {first[:110]}")
    for name, rid, mut in POSITIVE:
        rep = run(rid, mut)
        if rep.errors:
            wrong += 1
            print(f"WRONG  rejected(!)              {name}")
            for t, c, m in rep.errors[:5]:
                print(f"         [{c}] {Path(t).name if '/' in t or chr(92) in t else t}: {m[:140]}")
        else:
            n_acc += 1
            print(f"ok     accepted                 {name}")
    print(f"\nnegative controls: {n_rej}/{len(NEGATIVE)} rejected for the expected reason; "
          f"positive controls: {n_acc}/{len(POSITIVE)} accepted; wrong: {wrong}")
    return 1 if wrong else 0


if __name__ == "__main__":
    sys.exit(main())
