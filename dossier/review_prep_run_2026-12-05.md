# Review-prep run, 2026-12-05

Run state, written at launch so a fresh session can resume. Frozen when the run ends.

## Scope (after adversarial review of the plan; owner approved "proceed with surviving items")

| Track | Task | Done when |
|---|---|---|
| A | c004: find a 정조-era 실록 passage where courtiers acclaim the king with 千歲, or record a controlled negative | Candidate quotes (article id + verbatim 원문) or a negative with a known-answer and a nonsense control, written below; a draft superseding claim for the owner. Record files untouched |
| B | Independent check of every dossier claim by a model run that did not extract it, with planted errors mixed in blind (P3) | `dossier/verification/` holds per-claim verdicts, the planted-error key, the catch rate, and a triage list. Record files untouched |
| C | Exact KOGL credit line for the 실록 bulk dataset (data.go.kr 15053647) | Credit text quoted with URL and date; `schema/sources/src-sillok-wonmun.json` `attribution_text` filled only if read verbatim; validator 0 errors |
| D | NLK catalogue: holdings and call numbers for the six Visit 1 titles and the coloured 〈화성원행반차도〉 | A table with call number / location / status per title, or "not held" with the search used, written to `research/pilot_sources/nlk_holdings_check_2026-12-05.md` |

Cut by the review (offer later): re-reading the 3 example records; closing online gaps and the 고종·순종실록 download;
NMK image marks; 실록위키 licence; 호패 measurements.

## Rules for this run

- Never scan outside the project folder (owner rejected a disk-wide search). No local 실록 zip is used; 실록 text is
  read from sillok.history.go.kr article pages.
- itkc.or.kr is off limits (C4).
- Records are not edited: results go to new files for the owner to accept.
- Model calls go to the Anthropic API (cloud). Each item's result is cached to its own file, so a re-run skips done work.

## Shutdown

Verify each track's files exist and read one in full; run `python -B -I status.py --check`; list anything unfinished
below; confirm no background process is left running.

## Progress

(appended as tracks finish)

### Track C: 실록 credit line (done; source file not changed)

- **data.go.kr 15053647, read 2026-12-05** (https://www.data.go.kr/data/15053647/fileData.do, page and `?format=md`):
  이용허락범위 "공공저작물 : 출처표시 (제 1유형)(인공지능 학습용)"; 제공기관 교육부 국사편찬위원회; 등록일 2022-11-03;
  수정일 2026-08-31. **The page gives no credit line of its own.** [V]
- **KOGL Type 1 terms, read 2026-12-05** (https://www.kogl.or.kr/info/licenseType1.do): attribution is mandatory; the
  form is a template, quoted verbatim: "본 저작물은 'OOO(기관명)'에서 'OO년' 작성하여 공공누리 제O유형으로 개방한
  '저작물명(작성자:OOO)'을 이용하였으며, 해당 저작물은 'OOO(기관명), OOO(홈페이지 주소)'에서 무료로 다운받으실 수
  있습니다." A hyperlink to the source must be given where possible, and no wording may suggest endorsement. [V]
- **Proposed credit line** (template filled from the page above; not yet in `src-sillok-wonmun.json`, because the
  run rule allowed only a verbatim credit line and none exists):

  > 본 저작물은 '교육부 국사편찬위원회'에서 '2022년' 작성하여 공공누리 제1유형으로 개방한 '교육부 국사편찬위원회_조선왕조실록
  > 정보_실록원문(작성자: 국사편찬위원회)'을 이용하였으며, 해당 저작물은 '공공데이터포털,
  > https://www.data.go.kr/data/15053647/fileData.do'에서 무료로 다운받으실 수 있습니다.

  The one judgment call: 'OO년' is taken as the portal registration year (2022). The data was last modified in 2026.
  Owner to accept; then it goes into `attribution_text`.

### Track A: c004 (done)

Agent search of the 실록 원문 (controls passed: 呼千歲 includes wva_11902114_002; XQZJ = 0). Many 영조-era and two
정조-era passages show subjects acclaiming the king with 千歲. The main session re-found the five headline quotes; one
needed a closing quotation mark restored. Evidence, verdict and a drafted superseding claim are in
`c004_candidates_2026-12-05.md`.

### Track B: independent check + planted errors (done; P3 evidence)

- Output: `verification/` (see `dossier/README.md`). Figures come from `verification/triage_2026-12-05.md`, which
  `score_verification.py` generates from the result files.
- **Run 1 had an instrument defect:** the checker got the article body without the page's date header, so it
  flagged many dates and king identities as "not in the source". It was fixed by adding the header (`<p class="date">` and the
  breadcrumb). Run 1 is kept in `verification/results_run1/`.
- Run 2: two items first failed (one `max_tokens`, one classifier refusal). The fix was streaming, a higher limit and
  server-side fallback, tested on just those two; both then completed on claude-sonnet-5-5 itself.
- **The checker is not exhaustive.** cheonse-manse c005 (the 1392 萬歲 is on 乙未 = 7/16 at 太祖's residence, not on
  the 17th accession day) was flagged by run 1 and missed by run 2. The main session confirmed it from the 원문, and it
  is now on the review checklist.
- Spend: check calls ≈ $1.84 (run 1) + $1.76 (run 2) + test calls; planting calls (16 × Opus) not metered. Total well
  under $5.

### Track D: NLK holdings (done)

`research/pilot_sources/nlk_holdings_check_2026-12-05.md`. NLK holds 4 of the 7 items (화성성역의궤 역주 2016, 정조대왕의
수원행차도, 김문식 2020, 김동욱 1996), with call numbers. It does not hold the 2015 원행을묘정리의궤 국역, the 2005
증보판 (only the 2001 수정국역, 총서 10, is held) or the coloured 반차도 scroll. Held substitutes are listed. Controls
passed. The visit guide of 2026-12-04 is a dated record and was not edited; this file answers its [Q].

### Shutdown

- No background process or agent left running. The fetch cache stays in the session scratchpad and is re-fetchable.
- `status.py --check`: see below.
- At the time of this shutdown, no record had been edited. The owner then delegated the pending items ("proceed as
  per your call"); see the follow-up below.

### Follow-up after owner delegation (2026-12-05)

- `tools/apply_review_prep_2026-12-05.py` added four superseding draft claims (cheonse-manse c009→c004, c010→c005;
  yangnoyeon c008→c003; jangyongyeong c016→c008). It moved the summary, conflict and misconception references and set
  the 실록 credit line in `src-sillok-wonmun` (`attribution_text`). Before writing, every quote was re-found in the
  fetched source.
- The independent checker passed c009, c010 and c008. It flagged c016 because the 1802 year was missing from its
  quotes; a citation of the page's 1802 sentence was added, and the recheck passed
  (`verification/followup_corrections_2026-12-05.json`).
- The hwaseong c003 naming question was left for the owner (a judgment, not a confirmed error).
- Instrument fixes: `verify_claims.py` now keeps the frozen item map, because regenerating it after claims are added
  would mis-pair results. `status.py` now counts only live claims and shows superseded ones separately.
- Validation: 0 errors; drift checks pass. No claim is human-reviewed.

### Follow-up 2: everything except owner final calls (2026-12-05)

- **Rights:** the four unsettled quoted sources were read at source and recorded in the registry (rights_evidence V):
  우리역사넷 (NIKH policy: personal academic use only → §28 quotation), 실록위키 (no licence stated → default
  copyright, §28), Kim 2009 (KISTI terms 제13조③ allow fair quotation). `status.py` now derives a deposit-readiness
  section, which shows 0 open rights items.
- **P4 builder:** `tools/build_deposit.py` plus `deposit_metadata.json`. A draft build validates standalone. `--final`
  is refused on three owner gates: review (0/8), C6 and the creator name/ORCID. The output README was read in full,
  and one defect (it listed unquoted layers) was fixed.
- **c007 → c011:** the 21 articles and 25 occurrences reproduce (`c007_hoMansei_table_2026-12-05.md`). The split
  depends on three close calls, so c011 gives ranges, states the scope and lists the articles. The checker's
  remaining objection is only that corpus counts cannot be seen in single passages.
- **Gaps:** seven claims close four gaps (see the review checklist). myeollyugwan g002 was opened: the 실록 does not
  confirm 12旒.
- **Defect caught and repaired in this run:** a patch used `str.replace` with an empty search string and removed all
  spaces from six statements. The checker still passed five of them. All six were restored from their intended text
  and confirmed by exact comparison on disk, and a scan found no other space-stripped statement. Lesson: confirm an
  edit by comparing the text, not by a downstream check.
- **Wrong premise I gave the agents:** "k" ids are 국역 ids. 고종/순종 원문 ids are wza_/wzb_/wzc_. Corrected
  mid-run by message, and recorded in the agent files.
