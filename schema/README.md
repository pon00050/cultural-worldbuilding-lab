# Record schema v2 (solo package P1)

The build layer: the record and source schemas, the validator, the negative controls, the shared source registry
and the example records. v1 stays unchanged in `research/data_model/` as a record.

**This file describes structure and design only.** For how many sources and records exist and whether they
validate, run `python -B -I status.py` from the project root. The run that built v2, with its counts at the time
and how the examples were ported, is recorded in `schema_v2_build_record_2026-12-04.md`.

## Files

| Path | What it is |
|---|---|
| `record_schema_v2.json` | JSON Schema 2020-12 for one knowledge record |
| `source_schema_v2.json` | JSON Schema for one entry in the shared source registry |
| `sources/<source_id>.json` | The source registry, one file per source (the file name must equal `source_id`). Shared by every record, wherever the record lives |
| `examples/<record_id>.json` | Records ported from v1. When a dossier record supersedes one, the example file stays as it was (see "Which copy of a record is current" in `dossier/README.md`) |
| `validate.py` | Schema validation plus the cross-field rules that JSON Schema cannot express |
| `negative_controls_v2.py` | Broken variants that must each be rejected for their expected reason, plus variants that must pass |
| `schema_v2_build_record_2026-12-04.md` | Dated record of the build run. Never updated |

## How to run

```
python -B -I status.py                                 # whole project: current records, sources, controls
python -I schema/validate.py path/to/record.json ... [--sources DIR] [--excerpt-cap 200] [--quiet-warnings]
python -I schema/negative_controls_v2.py
```

Run with no paths, `validate.py` checks only `schema/examples/`. `status.py` checks the current record set
(dossier plus examples, superseded copies excluded) in one bundle, so cross-record references resolve.

Only stdlib and `jsonschema` (4.26 tested) are needed. Exit code: 0 = valid, 1 = any error, 2 = unreadable input.
Every error carries a code (for example `[CONF_GRADE]`). A control passes only if its record is rejected **with the
expected code**, so a rule that never fires cannot hide behind some other error.

## What changed from v1, and why

Each line names the finding that required the change.

| Change | Source finding |
|---|---|
| Kind-specific `field` vocabularies (core + concept/object, event, person, group, place, text), enforced with `if`/`then` on `kind`; `physical.*` only for concept/object | fill test "Fit of the `field` enum" (about 4 in 10 v1 claims used `other`); review r1 §6 risk 3; synthesis §3.4 item 1 |
| `kind` guidance: an institution is `group`, never `concept`; `record_id` kind code must match `kind` (`KIND_PREFIX`) | fill test suggestion 5 |
| `same_as.match` guide (an EncyKorea headword for the book about an event is `related`); EncyKorea id pattern `E\d{7}` | fill test suggestion 5; kocca_gap checklist (EncyKorea id) |
| `date_original` (text, calendar, precision, reign, year/month/day, `leap_month`, `day_ganji`, `sillok_article_id`, KASI `conversion`) beside every EDTF value; EDTF is Gregorian only | fill test suggestion 2; synthesis §3.4 item 2 and §4a (B9 rule) |
| A pre-1896 EDTF value with month or day precision is rejected unless a `date_original` backs it with a gregorian/julian calendar or a KASI conversion (`PRE1896_DATE`) | fill test "The trap" (a lunar 1795-06-18 accepted as Gregorian) |
| A lunisolar date needs `leap_month`; at day precision it also needs `day_ganji` (`LUNAR_DATE`). The validator rejects a conversion whose 干支 disagrees with the source (`GANJI`). It checks this two ways: against KASI's returned 干支, and against a 干支 computed from the Julian Day Number of the Gregorian date | reconciliation_history B9 (dropping the leap flag on 윤2-13 shifts the date by 30 days) |
| The 실록 article id encodes month, leap flag and day; the validator checks them against `date_original` (`SILLOK_ID_DATE`) | B9 (the XML's `L0`/`L1`) |
| `read_method` on citations (`full_text`, `ocr`, `model_summary`, `snippet`, `relayed`, `not_read`) replaces `seen_as`. Grade A/B needs a supporting full-text or OCR read (`GRADE_READ`). A also needs a primary source, and B a primary or secondary one (`GRADE_SOURCE_TYPE`) | fill test suggestion 3; review r1 §6 risk 9; synthesis §3.4 item 3 |
| `relayed` read method (with a required `relayed_from`): a quote copied from a project file where another run read the full text | Honesty rule for the port. The reconciliation read raw 실록 text, but the port run did not |
| Citation `supports: silent` (the source was checked and does not mention the point; it never counts as support) | fill test problem 4 (장용영 c003 "qualifies" because the page is silent) |
| Shared source registry `sources/` with `source_schema_v2.json`. One corpus entry for the 실록, with the article id as `locator`; a 실록 citation needs the id plus a verbatim quote (`SILLOK_LOCATOR`) | review r1 §6 risk 6; fill test suggestion 6; synthesis §3.4 item 5; kocca_gap checklist (실록 id + verbatim quote) |
| Rights per content layer on sources (`content_layer`, `rights_basis`, `kogl_type`, `kogl_ai`, `attribution_text`, `republish_mode`, `commercial_ok`, `terms_url`/`terms_checked_on`, `rights_evidence`, …). `republish_mode: full` needs a checked open basis. `rights_evidence` S/Q needs a `note` | rights_licensing "Proposed per-record rights field set"; review r1 §6 risk 5; synthesis §3.3; fill test suggestion 7 |
| `secondary_text` content layer, added to the rights_licensing set for modern authored prose (encyclopedia entries, web pages) | That set had no layer for a modern reference text |
| `quote_rights {content_layer, excerpt_chars}` on every quoted excerpt. `excerpt_chars` must equal the quote's length (`EXCERPT_COUNT`), the layer must exist on the source (`QUOTE_LAYER`), and a non-open layer is capped at 200 characters by default (`EXCERPT_CAP`, `--excerpt-cap`; owner decision D5) | rights_licensing (§28 short quotation, auditable length) |
| Failure-test fields: `polity_status` (scope and claim qualifier, checked against dates, `POLITY`); `attestation` with `search_log`; `counter_examples`; `corpus_counts`; record-level `common_misconceptions`; worldbuilding type `setting_transfer_note`; field `change_event` | kocca_gap_failure_test §4 checklist |
| A negative attestation is valid only if its known-answer control hit and its nonsense control returned 0 (`NEG_ATTEST`) | kocca_gap checklist (search log with controls); workspace measurement rule 2 |
| Minimum 20 characters for `reasoning` and `rank_reason`, whenever present (`SHORT_TEXT`) | fill test problem 1 (`"x"` passed) |
| `confidence: high` forbidden with grade C or D (`CONF_GRADE`) | fill test problem 2; review r1 §6 risk 2 |
| Worldbuilding items carry `inherited_grade`, which must equal the worst grade of their claims (`WB_GRADE`) | review r1 §6 risk 8; synthesis §3.4 item 4 |
| Durability and provenance: `generated_by {model, provider, date}`, `verification {verifier_type, independent_of}`, `reviewed_by` (ORCID), `supersedes` / `retracts` with reason, actor and date, claim `release_doi`, record `release.release_doi`, source `archived_url` | durability §D recommended rules 2–4; synthesis §3.4 item 6 |
| A superseded or retracted target must be marked so, and a tombstone must have a successor (`SUPERSEDE`); an agent run cannot verify its own extraction (`VERIFY_SELF`) | durability §D rule 3; synthesis §3.2 "agent agreement is not independent verification" |
| `qualifiers.where` may be a list | fill test suggestion 8 |
| Kept from v1: the fiction fence, citations required for A–C, reasoning required for interpretation/D, a rank reason for preferred/deprecated, referential checks, and a summary that never rests on a deprecated claim. Added: unique ids (`DUP_ID`) and file-name = id checks | review r1 §6 item 10 |
| `schema_version: "2.0.0"` on records and sources | brief |

## Open design questions

1. **No in-place edit of a published claim** (synthesis §3.4 item 6) needs a git-diff check against the last release.
   v0.1.0 was released on 2026-12-07. `dossier/tools/check_claims_unedited.py` compares records with a snapshot; a git-diff
   check against the release tag is still not built.
2. **Certainty axes.** v2 drops `seen_as` (replaced by `read_method`) but keeps `status`, `evidence_grade`,
   `confidence` and `rank`. Whether to drop `confidence` as well is open (review r1 §6 risk 2).
3. **Excerpt cap.** Fixed at 200 characters by D5. Open: whether translations get a lower cap.
4. **Pre-1582 dates.** EDTF here is proleptic Gregorian and the KASI Julian date is stored beside it. Confirm that this
   is the right export convention for Wikidata (which shows Julian dates before 1582).
5. **Uncertain calendar** (정약용's life dates): stored as `calendar: unknown` and not converted. Is that a gap to close,
   or an accepted state?
6. **Record length and review load** (review r1 §6 risk 1). Should `value.date_original` duplicate
   `qualifiers.when_original`, or should one refer to the other?
7. **Per-agent output and merging** (synthesis §3.4 item 7). One file per record and per source supports this, but
   claim-id allocation across parallel runs is still unsolved.
8. **The `sensitivity` flag** from the kocca_gap checklist (its value is contested) is not adopted.
9. **`attribution_text` for the 실록 KOGL-1 layer** is recorded. It is the KOGL template filled from the data.go.kr
   page, which the owner accepted on 2026-12-07 (`dossier/review_prep_run_2026-12-05.md`, Track C).

The schema questions the dossier raised (the 五禮 序例 locator pattern, grading controlled absences) were decided on
2026-12-07: see `DECISIONS.md` (Q3, Q4) and `schema_v3_changes_2026-12-07.md`.
