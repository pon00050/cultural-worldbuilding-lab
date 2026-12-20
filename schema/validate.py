"""Validator for Cultural Worldbuilding Lab records, schema v2.

Run:  python -I schema/validate.py                      (all of schema/examples/ against schema/sources/)
      python -I schema/validate.py FILE_OR_DIR ...  [--sources DIR] [--excerpt-cap N]

Stdlib + jsonschema only. A record is valid only when it passes BOTH the JSON Schema
(schema/record_schema_v2.json, schema/source_schema_v2.json) AND the cross-field rules below,
which JSON Schema cannot express. Every error carries a code so the negative controls can
check that each broken case is rejected for the right reason.

Exit code: 0 = all valid, 1 = any error, 2 = usage / unreadable input.
"""
import argparse
import json
import re
import sys
from pathlib import Path

from jsonschema import Draft202012Validator, FormatChecker

HERE = Path(__file__).resolve().parent
RECORD_SCHEMA_PATH = HERE / "record_schema_v2.json"
SOURCE_SCHEMA_PATH = HERE / "source_schema_v2.json"
DEFAULT_SOURCES = HERE / "sources"
DEFAULT_EXAMPLES = HERE / "examples"

# Configured cap on a quoted excerpt from any content layer whose republish_mode is not 'full'.
# Short quotation under 저작권법 §28; the number is a project setting, not a legal threshold.
DEFAULT_EXCERPT_CAP = 200
MIN_REASON_CHARS = 20
GREGORIAN_ADOPTED_YEAR = 1896  # Korea switched to the Gregorian calendar on 1896-01-01 (건양 1)
KOREAN_EMPIRE_YEAR = 1897

GRADE_ORDER = {"A": 0, "B": 1, "C": 2, "D": 3}  # higher = worse
FULL_READS = {"full_text", "ocr"}
KIND_CODE = {"concept": "con", "object": "obj", "person": "per", "group": "grp",
             "place": "plc", "event": "evt", "text": "txt"}
SILLOK_ID = re.compile(r"^[wk]([a-z]{2})_1(\d{2})(\d{2})([01])(\d{2})_(\d{3})$")
# 五禮 序例 and other undated articles (e.g. wda_20002016_001, 세종실록 五禮 吉禮序例). Their id digits start with 2 and are not
# a date, so the form may be cited as a locator but can never anchor a date_original. Form seen in one article [H].
SILLOK_ID_UNDATED = re.compile(r"^[wk][a-z]{2}_2\d{7}_\d{3}$")
EDTF_DATE = re.compile(r"^(-?\d{4})(?:-(\d{2}))?(?:-(\d{2}))?$")

STEMS = "甲乙丙丁戊己庚辛壬癸"
BRANCHES = "子丑寅卯辰巳午未申酉戌亥"


# ---------------------------------------------------------------- helpers

def jdn(y, m, d):
    """Julian Day Number of a proleptic Gregorian date (Fliegel-Van Flandern)."""
    a = (14 - m) // 12
    yy = y + 4800 - a
    mm = m + 12 * a - 3
    return d + (153 * mm + 2) // 5 + 365 * yy + yy // 4 - yy // 100 + yy // 400 - 32045


def day_ganji(y, m, d):
    """Sexagenary day name of a proleptic Gregorian date. JDN 2451545 (2000-01-01) is 戊午."""
    i = (jdn(y, m, d) + 49) % 60
    return STEMS[i % 10] + BRANCHES[i % 12]


def edtf_parts(value):
    """Split an EDTF string into (year, month|None, day|None) tuples for each plain date part.
    Parts that are open ('..'), unspecified ('X') or sets are skipped."""
    out = []
    if not isinstance(value, str):
        return out
    for part in value.split("/"):
        p = part.strip().strip("~?%[]{}")
        m = EDTF_DATE.match(p)
        if m:
            out.append((int(m.group(1)), int(m.group(2)) if m.group(2) else None,
                        int(m.group(3)) if m.group(3) else None))
        else:
            out.append(None)
    return out


class Report:
    def __init__(self):
        self.errors = []    # (target, code, message)
        self.warnings = []

    def err(self, target, code, msg):
        self.errors.append((target, code, msg))

    def warn(self, target, code, msg):
        self.warnings.append((target, code, msg))

    def codes(self):
        return {c for _, c, _ in self.errors}


def load_schemas():
    rs = json.loads(RECORD_SCHEMA_PATH.read_text(encoding="utf-8"))
    ss = json.loads(SOURCE_SCHEMA_PATH.read_text(encoding="utf-8"))
    Draft202012Validator.check_schema(rs)
    Draft202012Validator.check_schema(ss)
    fc = FormatChecker()
    return Draft202012Validator(rs, format_checker=fc), Draft202012Validator(ss, format_checker=fc)


# ---------------------------------------------------------------- date checks

def iter_date_originals(rng):
    if isinstance(rng, dict):
        for key in ("start", "end"):
            if isinstance(rng.get(key), dict):
                yield key, rng[key]


def check_date_original(rep, where, d):
    cal, prec = d.get("calendar"), d.get("precision")
    if cal == "lunisolar_joseon" and prec in ("month", "day") and "leap_month" not in d:
        rep.err(where, "LUNAR_DATE", "lunisolar date without leap_month (a dropped 윤 flag shifts the date by a month)")
    if cal == "lunisolar_joseon" and prec == "day" and not d.get("day_ganji"):
        rep.err(where, "LUNAR_DATE", "lunisolar day-precision date without day_ganji check value")
    if cal == "lunisolar_joseon" and prec == "day" and d.get("day_ganji_from") == "kasi":
        rep.warn(where, "GANJI_UNCHECKED", "day_ganji comes from KASI only; not checked against the source text")
    sid = d.get("sillok_article_id")
    if sid:
        m = SILLOK_ID.match(sid)
        if SILLOK_ID_UNDATED.match(sid):
            rep.err(where, "SILLOK_ID_DATE", f"{sid}: an undated 五禮/序例 article id cannot anchor a date")
        elif not m:
            rep.err(where, "ID_PATTERN", f"bad 실록 article id {sid!r}")
        else:
            _, _yr, mo, leap, dd, _ = m.groups()
            if d.get("month") is not None and int(mo) != d["month"]:
                rep.err(where, "SILLOK_ID_DATE", f"{sid}: month {int(mo)} != date_original.month {d['month']}")
            if "leap_month" in d and (leap == "1") != bool(d["leap_month"]):
                rep.err(where, "SILLOK_ID_DATE", f"{sid}: leap digit {leap} disagrees with leap_month={d['leap_month']}")
            if prec == "day" and d.get("day") is not None and int(dd) != d["day"]:
                rep.err(where, "SILLOK_ID_DATE", f"{sid}: day {int(dd)} != date_original.day {d['day']}")
    conv = d.get("conversion")
    if conv and d.get("day_ganji") and conv.get("ganji_returned") and d["day_ganji"] not in conv["ganji_returned"]:
        rep.err(where, "GANJI", f"KASI returned {conv['ganji_returned']} but the day's 干支 is {d['day_ganji']}: conversion rejected")
    if cal == "lunisolar_joseon" and prec == "year" and d.get("month") in (11, 12):
        rep.warn(where, "YEAR_BOUNDARY", "lunar 11/12월 may fall in the next Gregorian year")


def check_edtf_with_original(rep, where, edtf, rng):
    """Pre-1896 month/day precision EDTF must be backed by a date_original with a recorded conversion."""
    parts = edtf_parts(edtf)
    origs = dict(iter_date_originals(rng))
    for idx, p in enumerate(parts):
        if p is None:
            continue
        y, mo, dd = p
        if y >= GREGORIAN_ADOPTED_YEAR or mo is None:
            continue
        key = "start" if idx == 0 else "end"
        orig = origs.get(key) or (origs.get("start") if len(parts) == 1 else None)
        if orig is None:
            rep.err(where, "PRE1896_DATE", f"EDTF {edtf!r} has month/day precision before 1896 but no date_original ({key}); a lunar date may have been written as Gregorian")
            continue
        cal = orig.get("calendar")
        if cal in ("gregorian", "julian"):
            continue
        if cal != "lunisolar_joseon":
            rep.err(where, "PRE1896_DATE", f"EDTF {edtf!r}: month/day precision needs a gregorian/julian original or a KASI-converted lunisolar one (calendar={cal})")
            continue
        if dd is None:
            rep.err(where, "PRE1896_DATE", f"EDTF {edtf!r}: a lunar month is not a Gregorian month; convert to a day via KASI or store the year only")
            continue
        conv = orig.get("conversion")
        iso = f"{y:04d}-{mo:02d}-{dd:02d}"
        if not conv or conv.get("gregorian") != iso:
            rep.err(where, "PRE1896_DATE", f"EDTF {iso} is not the recorded KASI conversion of {orig.get('text')!r}")
            continue
        g = day_ganji(y, mo, dd)
        if orig.get("day_ganji") and orig["day_ganji"] != g:
            rep.err(where, "GANJI", f"{iso} is a {g} day but the source gives {orig['day_ganji']}: conversion rejected")


# ---------------------------------------------------------------- per-record rules

def short(text):
    return text is None or len(text.strip()) < MIN_REASON_CHARS


def check_record(rep, name, rec, sources, all_records, cap):
    where0 = name
    rid = rec.get("record_id", "?")
    kind = rec.get("kind")
    if isinstance(rid, str) and kind in KIND_CODE and not rid.startswith(f"cwl-{KIND_CODE[kind]}-"):
        rep.err(where0, "KIND_PREFIX", f"record_id {rid} does not carry kind code '{KIND_CODE[kind]}' for kind {kind}")
    if name.endswith(".json") and Path(name).stem != rid:
        rep.err(where0, "ID_PATTERN", f"file name {Path(name).name} does not match record_id {rid}")

    claims = rec.get("claims", [])
    by_id = {}
    for c in claims:
        cid = c.get("claim_id")
        if cid in by_id:
            rep.err(where0, "DUP_ID", f"duplicate claim_id {cid}")
        by_id[cid] = c
    for key, idf in (("conflicts", "conflict_id"), ("gaps", "gap_id"), ("worldbuilding", "item_id"),
                     ("common_misconceptions", "misconception_id")):
        seen = set()
        for it in rec.get(key, []):
            i = it.get(idf)
            if i in seen:
                rep.err(where0, "DUP_ID", f"duplicate {idf} {i}")
            seen.add(i)

    def claim_exists(ref, where):
        if not isinstance(ref, str):
            return
        if "#" in ref:
            r, c = ref.split("#", 1)
            if r == rid:
                if c not in by_id:
                    rep.err(where, "REF_CLAIM", f"unknown claim {ref}")
            elif r in all_records:
                if c not in {x.get("claim_id") for x in all_records[r].get("claims", [])}:
                    rep.err(where, "REF_CLAIM", f"unknown claim {ref}")
            else:
                rep.warn(where, "REF_EXTERNAL", f"{ref}: record not loaded in this run, not checked")
        elif ref not in by_id:
            rep.err(where, "REF_CLAIM", f"unknown claim {ref}")

    def source_exists(sid, where):
        if sid not in sources:
            rep.err(where, "REF_SOURCE", f"source {sid} is not in the registry")
            return None
        return sources[sid]

    def dead(c):
        return c.get("rank") == "deprecated" or c.get("review", {}).get("status") in ("superseded", "retracted")

    superseded_targets = set()
    for c in claims:
        cid = c.get("claim_id", "?")
        w = f"{where0}#{cid}"
        grade, conf = c.get("evidence_grade"), c.get("confidence")
        cits = c.get("citations", [])

        # text quality
        if (c.get("status") == "interpretation" or grade == "D" or "reasoning" in c) and short(c.get("reasoning")):
            rep.err(w, "SHORT_TEXT", f"reasoning shorter than {MIN_REASON_CHARS} characters: {c.get('reasoning')!r}")
        if (c.get("rank") in ("preferred", "deprecated") or "rank_reason" in c) and short(c.get("rank_reason")):
            rep.err(w, "SHORT_TEXT", f"rank_reason shorter than {MIN_REASON_CHARS} characters: {c.get('rank_reason')!r}")

        # certainty axes
        if conf == "high" and grade in ("C", "D"):
            rep.err(w, "CONF_GRADE", f"confidence 'high' is not allowed with grade {grade}")
        if grade in ("A", "B", "C") and not any(ct.get("supports") in ("supports", "qualifies") for ct in cits):
            rep.err(w, "GRADE_SUPPORT", f"grade {grade} but no citation that supports or qualifies the claim")
        if grade in ("A", "B"):
            full = [ct for ct in cits if ct.get("read_method") in FULL_READS and ct.get("supports") == "supports"]
            if not full:
                rep.err(w, "GRADE_READ", f"grade {grade} needs a supporting citation read as full_text/ocr; got "
                        + ", ".join(sorted({str(ct.get('read_method')) for ct in cits})) )
            else:
                types = {sources.get(ct.get("source_id"), {}).get("source_type") for ct in full}
                if grade == "A" and "primary" not in types:
                    rep.err(w, "GRADE_SOURCE_TYPE", "grade A needs a full-text read of a PRIMARY source")
                if grade == "B" and not types & {"primary", "secondary"}:
                    rep.err(w, "GRADE_SOURCE_TYPE", "grade B needs a full-text read of a primary or secondary source")

        # citations: referential, 실록 locator, excerpt rights
        for k, ct in enumerate(cits):
            cw = f"{w}.citations[{k}]"
            src = source_exists(ct.get("source_id"), cw)
            if src and src.get("source_db") == "sillok":
                if ct.get("locator_type") != "sillok_article_id" or not (SILLOK_ID.match(str(ct.get("locator", ""))) or SILLOK_ID_UNDATED.match(str(ct.get("locator", "")))):
                    rep.err(cw, "SILLOK_LOCATOR", "a 실록 citation must give the article id as locator (locator_type sillok_article_id)")
                if not ct.get("quote_original"):
                    rep.err(cw, "SILLOK_LOCATOR", "a 실록 citation must carry a verbatim quote_original")
            q = ct.get("quote_original")
            if q is not None:
                qr = ct.get("quote_rights") or {}
                n = qr.get("excerpt_chars")
                if n != len(q):
                    rep.err(cw, "EXCERPT_COUNT", f"excerpt_chars {n} != len(quote_original) {len(q)}")
                if src:
                    layers = {l.get("content_layer"): l for l in src.get("rights", [])}
                    layer = layers.get(qr.get("content_layer"))
                    if layer is None:
                        rep.err(cw, "QUOTE_LAYER", f"source {src['source_id']} has no rights layer '{qr.get('content_layer')}'")
                    elif layer.get("republish_mode") != "full" and len(q) > cap:
                        rep.err(cw, "EXCERPT_CAP", f"{len(q)} chars quoted from a non-open layer ({layer.get('republish_mode')}); cap is {cap}")

        for k, ce in enumerate(c.get("counter_examples", [])):
            source_exists(ce.get("source_id"), f"{w}.counter_examples[{k}]")
        for k, cc in enumerate(c.get("corpus_counts", [])):
            if cc.get("source_id"):
                source_exists(cc["source_id"], f"{w}.corpus_counts[{k}]")

        # attestation: a null is only as good as its controls
        att = c.get("attestation")
        if att:
            for k, sl in enumerate(att.get("search_log", [])):
                sw = f"{w}.attestation.search_log[{k}]"
                if sl.get("source_id"):
                    source_exists(sl["source_id"], sw)
                ka, ns = sl.get("known_answer_control", {}), sl.get("nonsense_control", {})
                if ka.get("hit_count", 0) < 1:
                    rep.err(sw, "NEG_ATTEST", "known-answer control returned nothing: the instrument cannot support any result")
                if ns.get("hit_count", 1) != 0:
                    rep.err(sw, "NEG_ATTEST", "nonsense control returned hits: the instrument cannot support a null")
                if att.get("status") == "not_attested_in_searched_corpus" and sl.get("hit_count", 1) != 0:
                    rep.err(sw, "NEG_ATTEST", "status not_attested but the logged search has hits")
            if att.get("status") == "not_attested_in_searched_corpus" and not att.get("search_log"):
                rep.err(w, "NEG_ATTEST", "a negative result needs a search_log")
            if att.get("controlled"):
                if grade != "D":
                    rep.err(w, "CONTROLLED_GRADE", f"a controlled negative stays grade D, not {grade}")
                if att.get("status") != "not_attested_in_searched_corpus":
                    rep.err(w, "CONTROLLED_STATUS", "the controlled flag marks a measured absence: status must be not_attested_in_searched_corpus")

        # dates
        q_ = c.get("qualifiers", {})
        for key, d in iter_date_originals(q_.get("when_original")):
            check_date_original(rep, f"{w}.qualifiers.when_original.{key}", d)
        if "when" in q_:
            check_edtf_with_original(rep, f"{w}.qualifiers.when", q_["when"], q_.get("when_original"))
        v = c.get("value", {})
        for key, d in iter_date_originals(v.get("date_original")):
            check_date_original(rep, f"{w}.value.date_original.{key}", d)
        if "date" in v:
            check_edtf_with_original(rep, f"{w}.value.date", v["date"], v.get("date_original"))
        if v.get("record_ref") and v["record_ref"] not in all_records:
            rep.warn(w, "REF_EXTERNAL", f"record_ref {v['record_ref']} not loaded in this run, not checked")
        pol = q_.get("polity_status")
        for p in edtf_parts(q_.get("when")):
            if p and pol == "joseon_kingdom" and (p[0] > KOREAN_EMPIRE_YEAR or p[0] < 1392):
                rep.err(w, "POLITY", f"polity_status joseon_kingdom but when={q_.get('when')}")
            if p and pol == "korean_empire" and p[0] < KOREAN_EMPIRE_YEAR:
                rep.err(w, "POLITY", f"polity_status korean_empire but when={q_.get('when')}")

        # provenance and correction links
        for ref in c.get("provenance", {}).get("derived_from_claims", []):
            claim_exists(ref, w)
        ver = c.get("verification", {})
        if ver.get("verifier_type") == "agent" and ver.get("run_id") and ver.get("run_id") == c.get("provenance", {}).get("run_id"):
            rep.err(w, "VERIFY_SELF", "a run cannot verify its own extraction (verification.run_id == provenance.run_id)")
        for link, want in (("supersedes", ("superseded",)), ("retracts", ("retracted",))):
            if link in c:
                ref = c[link].get("claim_ref", "")
                claim_exists(ref, w)
                local = ref.split("#")[-1] if (("#" not in ref) or ref.startswith(rid + "#")) else None
                if local in by_id:
                    if local == cid:
                        rep.err(w, "SUPERSEDE", f"{link} points at itself")
                    elif by_id[local].get("review", {}).get("status") not in want:
                        rep.err(w, "SUPERSEDE", f"{link} {local} but {local}.review.status is not {want[0]}")
                    superseded_targets.add(local)
    for c in claims:
        if c.get("review", {}).get("status") in ("superseded", "retracted") and c.get("claim_id") not in superseded_targets:
            rep.err(f"{where0}#{c.get('claim_id')}", "SUPERSEDE", "marked superseded/retracted but no claim supersedes/retracts it")

    # record-level references
    summ = rec.get("summary", {})
    for ref in summ.get("based_on_claims", []):
        claim_exists(ref, f"{where0}.summary")
        if ref in by_id and dead(by_id[ref]):
            rep.err(f"{where0}.summary", "SUMMARY_DEPRECATED", f"summary rests on deprecated/superseded claim {ref}")
    for x in rec.get("conflicts", []):
        for ref in x.get("claim_ids", []):
            claim_exists(ref, f"{where0}.{x.get('conflict_id')}")
    for g in rec.get("gaps", []):
        for ref in g.get("closed_by_claims", []):
            claim_exists(ref, f"{where0}.{g.get('gap_id')}")
    for m in rec.get("common_misconceptions", []):
        for ref in m.get("corrected_by_claims", []):
            claim_exists(ref, f"{where0}.{m.get('misconception_id')}")
    for vr in rec.get("visual_references", []):
        for ref in vr.get("depicts_claims", []):
            claim_exists(ref, f"{where0}.visual {vr.get('label')}")
    for wb in rec.get("worldbuilding", []):
        ww = f"{where0}.{wb.get('item_id')}"
        for ref in wb.get("based_on_claims", []):
            claim_exists(ref, ww)
        grades = [by_id[r].get("evidence_grade") for r in wb.get("based_on_claims", []) if r in by_id]
        worst = max(grades, key=lambda g: GRADE_ORDER.get(g, 3)) if grades else "D"
        if wb.get("inherited_grade") != worst:
            rep.err(ww, "WB_GRADE", f"inherited_grade {wb.get('inherited_grade')} but the weakest claim it rests on is grade {worst}")
    sc = rec.get("scope", {})
    for p in edtf_parts(sc.get("when")):
        if p and p[0] < GREGORIAN_ADOPTED_YEAR and p[1] is not None:
            rep.err(f"{where0}.scope", "PRE1896_DATE", "scope.when must be year precision before 1896 (no date_original slot)")


def check_source(rep, name, src, sources):
    sid = src.get("source_id")
    if name.endswith(".json") and Path(name).stem != sid:
        rep.err(name, "SRC_FILENAME", f"file name {Path(name).name} does not match source_id {sid}")
    for d in src.get("derived_from", []):
        if d not in sources:
            rep.err(name, "REF_SOURCE", f"derived_from {d} is not in the registry")
    layers = [l.get("content_layer") for l in src.get("rights", [])]
    if len(layers) != len(set(layers)):
        rep.err(name, "DUP_ID", "rights has two entries for the same content_layer")


# ---------------------------------------------------------------- bundle entry point

def validate_bundle(records, sources, cap=DEFAULT_EXCERPT_CAP, validators=None):
    """records / sources: lists of (name, dict). Returns a Report."""
    rv, sv = validators or load_schemas()
    rep = Report()
    reg = {}
    for name, s in sources:
        for e in sorted(sv.iter_errors(s), key=lambda e: list(e.path)):
            rep.err(name, "SRC_SCHEMA", f"{list(e.path)} {e.message[:220]}")
        sid = s.get("source_id")
        if sid in reg:
            rep.err(name, "DUP_ID", f"duplicate source_id {sid}")
        reg[sid] = s
    for name, s in sources:
        check_source(rep, name, s, reg)
    all_records = {}
    for name, r in records:
        rid = r.get("record_id")
        if rid in all_records:
            rep.err(name, "DUP_ID", f"duplicate record_id {rid}")
        all_records[rid] = r
    for name, r in records:
        for e in sorted(rv.iter_errors(r), key=lambda e: list(e.path)):
            rep.err(name, "SCHEMA", f"{list(e.path)} {e.message[:220]}")
        check_record(rep, name, r, reg, all_records, cap)
    return rep


def _load_dir_or_file(p):
    p = Path(p)
    files = sorted(p.glob("*.json")) if p.is_dir() else [p]
    out = []
    for f in files:
        try:
            out.append((str(f), json.loads(f.read_text(encoding="utf-8"))))
        except (OSError, json.JSONDecodeError) as e:
            print(f"UNREADABLE {f}: {e}")
            sys.exit(2)
    return out


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("paths", nargs="*", default=[str(DEFAULT_EXAMPLES)])
    ap.add_argument("--sources", default=str(DEFAULT_SOURCES))
    ap.add_argument("--excerpt-cap", type=int, default=DEFAULT_EXCERPT_CAP)
    ap.add_argument("--quiet-warnings", action="store_true")
    a = ap.parse_args(argv)
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    sources = _load_dir_or_file(a.sources)
    records = []
    for p in a.paths:
        records += _load_dir_or_file(p)
    rep = validate_bundle(records, sources, cap=a.excerpt_cap)
    for name, _ in sources + records:
        errs = [e for e in rep.errors if e[0].startswith(name)]
        label = "FAIL" if errs else "ok  "
        print(f"{label} {Path(name).relative_to(HERE.parent) if Path(name).is_absolute() and HERE.parent in Path(name).parents else name}"
              + (f"  ({len(errs)} error(s))" if errs else ""))
        for t, code, msg in errs:
            print(f"       [{code}] {t.replace(name, '') or '(file)'}: {msg}")
    if not a.quiet_warnings:
        for t, code, msg in rep.warnings:
            print(f"warn [{code}] {Path(t.split('#')[0]).name}{('#' + t.split('#', 1)[1]) if '#' in t else ''}: {msg}")
    n_claims = sum(len(r.get("claims", [])) for _, r in records)
    print(f"\n{len(records)} record(s), {n_claims} claim(s), {len(sources)} source(s): "
          f"{len(rep.errors)} error(s), {len(rep.warnings)} warning(s)")
    return 1 if rep.errors else 0


if __name__ == "__main__":
    sys.exit(main())
