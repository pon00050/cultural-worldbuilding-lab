# Demo dossier (solo package P2)

The first set of publishable-shape records: Hwaseong-1795 events plus three "controversy explainers" (冕旒冠 9류/12류,
千歲/萬歲, 薨/昇遐 by period). The owner approved the scope in `DECISIONS.md` D4. An AI model drafted every claim, and
nothing counts as reviewed until the owner sets `review.status: human_reviewed` on the record.

**This file describes structure only.** For records, claim counts, grades, review state, validation and the open
gaps (including the library-visit list for P6), run from the project root:

```
python -B -I status.py
```

## Files

| Path | What it is |
|---|---|
| `records/<kind>/<record_id>.json` | The records. One file per record; the file name equals `record_id` |
| `review_checklist.md` | The owner's per-record review checklist |
| `p2_build_record_2026-12-04.md` | Dated record of the run that built the dossier: how the evidence was read, the controls, the claims that most need review. Never updated |
| `tools/build_index.py` | Builds the 실록 JSONL index from the bulk zip (read-only, by path): `python -I dossier/tools/build_index.py <zip> <out.jsonl>` |
| `tools/quote_check.py` | Re-finds every quote in its cited text: `python -I dossier/tools/quote_check.py <project_root> <index.jsonl> <web_dir>` |
| `verification/` | Independent claim check with planted errors (solo package P3): `triage_<date>.md` (start here when reviewing), `planted_key_<date>.json`, `item_map_<date>.json`, per-item `results/` (and `results_run1/`, the first run before its instrument was fixed) |
| `tools/verify_claims.py` | Runs that check, resumably: `python -I dossier/tools/verify_claims.py <cache_dir>`. The cache holds the 실록 국역 and stays outside the project |
| `tools/score_verification.py` | Scores the check and writes the triage file: `python -B -I dossier/tools/score_verification.py` |
| `c004_candidates_2026-12-05.md`, `c007_hoMansei_table_2026-12-05.md`, `gap_search_empire_deposed_2026-12-05.md`, `review_prep_run_2026-12-05.md` | Dated records of the 2026-12-05 runs: evidence searches behind the corrections (c004, c007) and the gap search, plus the run's state and results |
| `tools/apply_review_prep_2026-12-05.py` | The corrections applied on 2026-12-05 as superseding claims; each quote is re-found in the source before writing |
| `tools/build_deposit.py`, `deposit_metadata.json` | P4: assembles the public deposit (records, cited sources, schema, README, Zenodo and citation metadata, checksums) into an empty directory: `python -B -I dossier/tools/build_deposit.py <out_dir>`. `--final` refuses until every gate passes (owner review, C6 licences, validator, rights, creator and ORCID); the gates are read from the files, and `DEPOSIT_STATUS.md` in the output lists them. The metadata file holds only the inputs the owner sets |
| `tools/gen_p2.py` | The generator that wrote the first drafts, kept so counts and date conversions trace to code. It refuses to overwrite a record that is no longer `draft` |
| `owner_review_log_2026-12.md`, `tools/apply_owner_review.py` | One line per owner approval, written by the tool that sets `human_reviewed` and adds the owner's `reviewed_by`. Append-only; corrections are new lines |
| `review_packet_2026-12-07.md`, `tools/build_review_packet.py` | The generated per-record review packet (derived from the records, `verification/` and the checklist; regenerate, never edit) |
| `deposit_gate_report_2026-12-07.md`, `release_v0.1.0_2026-12-07.md` | Dated records: the deposit gates before the review, and the published release (DOI, checksum, how it was reviewed) |
| `verification/triage_corrections_2026-12-07/` | The claude-opus-5-5 check of every correction written on 2026-12-07, one file per claim. Failed first attempts are kept as `*_attempt1_*` |
| `tools/apply_*_2026-12-07.py` | The 2026-12-07 corrections as superseding claims, one script per record or fix. Each re-finds every quote in its source, needs a 'supported' Opus verdict before writing, and is idempotent |
| `tools/check_claims_unedited.py` | Compares the live records with a pre-run snapshot and fails on any claim edited in place or any `human_reviewed` not in the owner log |
| `tools/records_lib.py` | Which copy of each record is current; shared by `status.py` and `build_site.py` |
| `tools/leak_scan.py`, `tools/make_public_repo.py`, `tools/public_repo/` | The public repository: `make_public_repo.py <dir>` copies the public file set, adds the templates in `public_repo/` (README, licences, Pages workflow) and refuses on any leak-scan hit. `leak_scan.py --control` proves the scan works. Launch record: `site_launch_2026-12-20.md` |
| `tools/build_site.py`, `tools/upload_zenodo.py` | The static-page generator (`python -B -I dossier/tools/build_site.py site`: a page per record plus an index; each banner states the record's real review mode; writes only where told) and the Zenodo draft uploader, which never publishes |
| `tools/verify_claims_gemini.py`, `verification/crossfamily_gemini_2026-12-10/`, `tools/score_crossfamily_gemini.py`, `verification/crossfamily_gemini_report_2026-12-10.md` | The cross-family check (D14): the 2026-12-05 instrument re-run with a Google Gemini model over the planted items and every live claim, one result file per item (resumable), then scored into the dated report. The 국역 cache stays outside the project |
| `tools/apply_gemini_flag_corrections_2026-12-10.py`, `verification/gemini_flag_corrections_2026-12-10/` | Superseding claims for the three claims that check flagged, each checked by Gemini before writing; entered as `draft`, awaiting the owner's review, and not in v0.1.0 |
| `owner_check_packet_2026-12-10.md`, `tools/build_owner_check_packet.py` | The owner's claim-by-claim check sheet for the records approved on a recommendation (D8, D13; the owner's own work per D14.5). Generated; answers go through `apply_owner_review.py` |
| `standards_mapping_2026-12-10.md`, `authority_links_2026-12-10.json` | Dated proposals answering an external reviewer's point (private correspondence, not in the public repository): a mapping of the schema to PROV-O and CIDOC-CRM (not yet checked against the standards' own texts) and authority identifiers for the records. No record was changed |

The 실록 bulk zip comes from data.go.kr (KOGL Type 1). The zip and its index live outside the project; their paths
are passed as arguments and are not recorded here.

## Which copy of a record is current

A record may exist in more than one place (v1 in `research/data_model/fill_test/`, v2 in `schema/examples/`, and
here). **Rule: the current copy is the one whose `record_provenance.ported_from` is not named by another copy.**
`status.py` applies the rule, lists every superseded copy, and its `--check` fails if two copies are ambiguous. When
you upgrade a record, set `ported_from` to the file you started from; nothing else needs updating.

## How to check any claim in under a minute (the exit test)

Example: `cwl-evt-bongsudang-jinchan#c001`, "1795년 윤2월 13일(양력 1795-04-02) 정조는 화성행궁 봉수당에서 혜경궁에게 진찬을 올렸다."

1. Open `records/event/cwl-evt-bongsudang-jinchan.json` and find `"claim_id": "c001"`.
2. Read `citations[0].locator`: `wva_11902113_001`, and its `quote_original`: `○乙未/御奉壽堂, 進饌于惠慶宮。`
3. Open `https://sillok.history.go.kr/id/wva_11902113_001`. The 원문 on that page carries the quoted sentence.
4. Check the date: `qualifiers.when_original` gives 윤2월 (`leap_month: true`), the day 乙未, and the KASI conversion
   1795-04-02 with the returned 干支 을미(乙未).

The same three fields (locator, quote_original, when_original) are on every 실록 claim.

## Reviewing

Follow `review_checklist.md` (completed 2026-12-07) and, for a new review, `tools/build_review_packet.py`. Never edit a claim in place: add a new claim with `supersedes`. Open questions the
dossier raised for the owner are tracked in `DECISIONS.md`.
