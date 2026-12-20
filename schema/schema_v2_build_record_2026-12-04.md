# Build record: record schema v2 (P1 of the solo package), run of 2026-12-04

**A dated record of one run. Do not update it.** Its counts were true when the run ended (for example, the 17 sources
have since grown). For the current state, run `python -B -I status.py` from the project root. Navigation and design
rationale are in `README.md`.

Built 2026-12-04, run `20261204-schema_v2-port`. v1 stays unchanged in `research/data_model/` as a record.

## Files

| Path | What it is |
|---|---|
| `record_schema_v2.json` | JSON Schema 2020-12 for one knowledge record |
| `source_schema_v2.json` | JSON Schema for one entry in the shared source registry |
| `sources/<source_id>.json` | The registry: 17 sources, one file each (the file name must equal `source_id`) |
| `examples/<record_id>.json` | 4 records ported from v1: 호패 (concept), 을묘원행 (event), 정약용 (person), 장용영 (group) |
| `validate.py` | Schema validation plus the cross-field rules that JSON Schema cannot express |
| `negative_controls_v2.py` | 28 broken variants, each of which must be rejected for its expected reason, plus 4 that must pass |

## How to run

```
python -I schema/validate.py                         # all examples against the registry
python -I schema/validate.py path/to/record.json ... [--sources DIR] [--excerpt-cap 200] [--quiet-warnings]
python -I schema/negative_controls_v2.py
```

Only stdlib and `jsonschema` (4.26 tested) are needed. Exit code: 0 = valid, 1 = any error, 2 = unreadable input.
Every error carries a code (for example `[CONF_GRADE]`). A control passes only if its record is rejected **with the
expected code**, so a rule that never fires cannot hide behind some other error.

Results on 2026-12-04:
- all 4 examples and all 17 sources are valid, with 0 errors and 7 warnings (`GANJI_UNCHECKED`, explained below);
- 28 of 28 negative controls are rejected for the expected reason;
- 4 of 4 positive controls are accepted.

## What changed from v1, and why

Each line names the finding that required the change.

| Change | Source finding |
|---|---|
| Kind-specific `field` vocabularies (core + concept/object, event, person, group, place, text), enforced with `if`/`then` on `kind`; `physical.*` only for concept/object | fill test "Fit of the `field` enum" (about 4 in 10 claims used `other`); review r1 §6 risk 3; synthesis §3.4 item 1. After the port, 0 of 59 claims use `other` |
| `kind` guidance: an institution is `group`, never `concept`; `record_id` kind code must match `kind` (`KIND_PREFIX`) | fill test suggestion 5 |
| `same_as.match` guide (an EncyKorea headword for the book about an event is `related`); EncyKorea id pattern `E\d{7}` | fill test suggestion 5; kocca_gap checklist (EncyKorea id) |
| `date_original` (text, calendar, precision, reign, year/month/day, `leap_month`, `day_ganji`, `sillok_article_id`, KASI `conversion`) beside every EDTF value; EDTF is Gregorian only | fill test suggestion 2; synthesis §3.4 item 2 and §4a (B9 rule) |
| A pre-1896 EDTF value with month or day precision is rejected unless a `date_original` backs it with a gregorian/julian calendar or a KASI conversion (`PRE1896_DATE`) | fill test "The trap" (a lunar 1795-06-18 accepted as Gregorian) |
| A lunisolar date needs `leap_month`; at day precision it also needs `day_ganji` (`LUNAR_DATE`). The validator rejects a conversion whose 干支 disagrees with the source (`GANJI`). It checks this two ways: against KASI's returned 干支, and against a 干支 computed from the Julian Day Number of the Gregorian date | reconciliation_history B9 (dropping the leap flag on 윤2-13 shifts the date by 30 days) |
| The 실록 article id encodes month, leap flag and day; the validator checks them against `date_original` (`SILLOK_ID_DATE`) | B9 (the XML's `L0`/`L1`) |
| `read_method` on citations (`full_text`, `ocr`, `model_summary`, `snippet`, `relayed`, `not_read`) replaces `seen_as`. Grade A/B needs a supporting full-text or OCR read (`GRADE_READ`). A also needs a primary source, and B a primary or secondary one (`GRADE_SOURCE_TYPE`) | fill test suggestion 3; review r1 §6 risk 9; synthesis §3.4 item 3 |
| `relayed` read method (with a required `relayed_from`): a quote copied from a project file where another run read the full text | Honesty rule for this port. The reconciliation read raw 실록 text, but this run did not |
| Citation `supports: silent` (the source was checked and does not mention the point; it never counts as support) | fill test problem 4 (장용영 c003 "qualifies" because the page is silent) |
| Shared source registry `sources/` with `source_schema_v2.json`. One corpus entry for the 실록, with the article id as `locator`; a 실록 citation needs the id plus a verbatim quote (`SILLOK_LOCATOR`) | review r1 §6 risk 6; fill test suggestion 6; synthesis §3.4 item 5; kocca_gap checklist (실록 id + verbatim quote) |
| Rights per content layer on sources (`content_layer`, `rights_basis`, `kogl_type`, `kogl_ai`, `attribution_text`, `republish_mode`, `commercial_ok`, `terms_url`/`terms_checked_on`, `rights_evidence`, …). `republish_mode: full` needs a checked open basis. `rights_evidence` S/Q needs a `note` | rights_licensing "Proposed per-record rights field set"; review r1 §6 risk 5; synthesis §3.3; fill test suggestion 7 |
| `secondary_text` content layer, added to the rights_licensing set for modern authored prose (encyclopedia entries, web pages) | That set had no layer for a modern reference text |
| `quote_rights {content_layer, excerpt_chars}` on every quoted excerpt. `excerpt_chars` must equal the quote's length (`EXCERPT_COUNT`), the layer must exist on the source (`QUOTE_LAYER`), and a non-open layer is capped at 200 characters by default (`EXCERPT_CAP`, `--excerpt-cap`) | rights_licensing (§28 short quotation, auditable length) |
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

## How the examples were ported

- The sources moved to the registry. A v1 per-article 실록 source became citations of `src-sillok-wonmun` with the article
  id as locator.
- **Honesty rule: no grade was raised.** v1's [V] reads were WebFetch model summaries (see
  `research/data_model/data_model_url_log_2026-12-04.md`), so they are `read_method: model_summary`. Four 호패 claims
  dropped from B to C for that reason, and four high confidences (three 호패, one 정약용) became medium. Each case is noted in the claim's
  `review.notes`.
- **The reconciliation corrections were added as new claims**, superseding the old ones where those were wrong.
  - 호패: 1675 지패 → 1677 號牌 for 사대부 → 1685 for all (c020–c023, superseding c009). 號牌/戶牌 attestation with
    corpus counts and the search controls (c019, superseding c003). The code reasoning was updated (c024–c026,
    superseding c016). Abolition: 성종 즉위년 12월 6일 = Gregorian **1470-01-16**, so the year is not 1469 in Gregorian
    terms.
  - 을묘원행: two banquets, 윤2-13 at 봉수당 (1795-04-02, 乙未) and 6-18 in 창경궁 (1795-08-02, 丁酉) (c010, c011). Procession
    dates 1795-03-29/04-05 (c012); both ends were queried from KASI in this run.
  - 정약용: 「성설」 late 1792 (c011, preferred, superseding c004).
  - 장용영: no corrections; the field remap and `silent` only.
- The 실록 quotes are `relayed` from `research/reviews/reconciliation_history_2026-12-04.md`. They were not re-read in
  this run, so every ported claim is grade C or D. Re-reading the bulk XML would let several reach grade A; that is P2.
- KASI conversions were run in this run (8 dates). All 8 KASI 干支 values match the validator's independent JDN
  computation. Where only KASI gives the 干支 (the 실록 article does not print it), the validator warns
  `GANJI_UNCHECKED`: 7 warnings.
- The port was done by a one-off script kept outside the project, because the brief limited the files to write. The
  outputs record their origin in `provenance.ported_from`.

## Open design questions

1. **No in-place edit of a published claim** (synthesis §3.4 item 6) needs a git-diff check against the last release.
   It is not built, because there is no repository or release yet. Add it with P4.
2. **Certainty axes.** v2 drops `seen_as` (replaced by `read_method`) but keeps `status`, `evidence_grade`,
   `confidence` and `rank`. Whether to drop `confidence` as well is open (review r1 §6 risk 2).
3. **Excerpt cap.** 200 characters is a project setting, not a legal threshold. The owner should fix it, and decide
   whether translations get a lower cap.
4. **Pre-1582 dates.** EDTF here is proleptic Gregorian and the KASI Julian date is stored beside it. Confirm that this
   is the right export convention for Wikidata (which shows Julian dates before 1582).
5. **Uncertain calendar** (정약용's life dates): stored as `calendar: unknown` and not converted. Is that a gap to close,
   or an accepted state?
6. **Record length and review load** (review r1 §6 risk 1). The structured date blocks make records longer. Should
   `value.date_original` duplicate `qualifiers.when_original` (c012 does), or should one refer to the other?
7. **Record-to-record references** to records not loaded in a run only produce a warning. When the dossier grows,
   decide whether the validator always loads the whole record set.
8. **The `sensitivity` flag** from the kocca_gap checklist (its value is contested) is not adopted.
9. **Per-agent output and merging** (synthesis §3.4 item 7). One file per record and per source supports this, but
   claim-id allocation across parallel runs is still unsolved.
10. **`attribution_text` for the 실록 KOGL-1 layer** is null: the exact credit string has not been recorded yet.
