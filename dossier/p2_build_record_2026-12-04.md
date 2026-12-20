# Build record: demo dossier v0.1 (P2), run of 2026-12-04

**A dated record of one run. Do not update it.** Its counts and tables were true when the run ended. For the
current state of the records, run `python -B -I status.py` from the project root. Navigation is in `README.md`.

Built 2026-12-04, run `20261204-p2-dossier`, by claude-opus-5-5. The scope was approved by the owner in DECISIONS.md D4.
At the end of the run, every claim was AI-drafted and none was human-reviewed.

## Records at the end of the run (8 records, 64 claims)

| Record | Kind | Claims | A | B | C | D | What it answers |
|---|---|---|---|---|---|---|---|
| `records/event/cwl-evt-hwaseong-seongyeok.json` 화성 성역 (華城城役) | event | 10 | 8 | 1 | 1 | 0 | Milestones 1793–1796 (renaming, naming, 상전, 의궤), and the cost: the king's "幾近八十萬" vs the 873,517냥 budget |
| `records/event/cwl-evt-bongsudang-jinchan.json` 봉수당 진찬 | event | 6 | 6 | 0 | 0 | 0 | 1795 윤2-13 (1795-04-02); the king himself leads the 千歲; the second banquet on 6-18 |
| `records/event/cwl-evt-nangnamheon-yangnoyeon.json` 낙남헌 양로연 | event | 7 | 7 | 0 | 0 | 0 | 1795 윤2-14 (1795-04-03); 15 + 374 elders, yellow cloths on their staffs, 呼千歲 |
| `records/concept/cwl-con-geojunggi.json` 거중기 | concept | 4 | 0 | 3 | 0 | 1 | Definition and 기중도설 (EncyKorea, raw read); the name never occurs in the 실록 (negative result with controls) |
| `records/group/cwl-grp-jangyongyeong.json` 장용영 (**upgrade** of `schema/examples/`) | group | 15 | 5 | 0 | 10 | 0 | c011–c015 are new full-text 실록 claims: 1785 장용위, the 1793 외영, its paper strength, its stated purpose, the 1802 abolition |
| `records/concept/cwl-con-myeollyugwan.json` 冕旒冠 | concept | 8 | 2 | 5 | 0 | 1 | Explainer: 9류 for the king (Ming grant, 1403; still in 1720), 12류 from 1897; 十二旒 = 0 in the 실록 |
| `records/concept/cwl-con-cheonse-manse.json` 千歲 / 萬歲 | concept | 8 | 8 | 0 | 0 | 0 | Explainer: the court rite says 千歲; 萬歲 for imperial rites; counter-examples at 1392 and 1506; all 21 呼萬歲 hits classified |
| `records/concept/cwl-con-hung-seungha.json` 薨 / 昇遐 | concept | 6 | 6 | 0 | 0 | 0 | Explainer: death-by-death table of 22 kings. 上薨 through 선조 (1608), 昇遐 from 효종 (1659); 1608–1659 mixed; 현종개수실록 writes 薨 for 효종 |
| **Total** | | **64** | **42** | **9** | **11** | **2** | |

The two D claims are measured absences (擧重機 and 十二旒 in the 실록, each with its controls). The schema cannot
grade an absence above D, because grades A–C need a supporting citation. That is a schema question for the owner (below).

The 을묘원행 example (`schema/examples/cwl-evt-eulmyo-wonhaeng.json`) was **not** duplicated. The 봉수당 and 양로연
records re-read its key 실록 articles at grade A, and `cwl-evt-bongsudang-jinchan#c004` links to it. The 장용영
example file itself was left unchanged. The dossier copy keeps c001–c010 as they were and adds c011–c015.

## How the evidence was read

- **실록:** the local bulk zip (KOGL Type 1, AI-training mark) was parsed by path with `python -I`
  (`tools/build_index.py`). It yields 380,974 level5 articles, the same total as the failure test.
  - Every 실록 quote (73 quotes, plus 2 counter-example spans) was re-found verbatim in its cited article by
    `tools/quote_check.py`, with 0 misses. That check is the `verification` on each claim. It runs in the same model and
    session, so it checks the quote, not the reading.
  - Translations (`translation_by: agent`) are working glosses for review, not publishable translations.
- **Corpus counts:** substring matches in the 한문 paragraph text, with headlines excluded. Every count was run with two
  controls:
  - known answer: 華城 = 225 articles / 338 occurrences, as in the failure test;
  - nonsense: XQZJ = 0.

  The failure test's numbers were reproduced exactly: 呼千歲 52, 呼萬歲 25, 昇遐 483, 王薨 60 (occurrences).
- **Web pages:** EncyKorea 면류관 and 거중기, and 실록위키 면류관 and 화성, were fetched with `curl -A "Mozilla/5.0"` and
  their tags stripped locally. Only the quoted sentences count as `full_text`, and the quote check re-found all 10.
  Quotes relayed from `research/reviews/` stay `relayed`, grade C.
- **Dates:** 8 lunar dates were converted with KASI `/life/lunc` in this run. Each stores the leap flag and the day
  干支 from the 실록 XML day header, and every KASI 干支 matched. The validator also recomputes the 干支 from the
  Julian Day Number.
- **Images:** NMK 신수20000, 덕수1042 and 신수201 are cited by object number and museum page only (URLs from the
  pilot-sources log). Nothing was downloaded, and P2 did not re-check their KOGL marks (`rights_evidence: S`).

## Validation (2026-12-04)

- `python -I schema/validate.py <each file>`: 8 of 8 records, **0 errors**. 2 warnings, both `REF_EXTERNAL`
  (a link to `cwl-evt-eulmyo-wonhaeng`, which lives in `schema/examples/`).
- `python -I schema/validate.py` (the examples): 0 errors, with the same 7 warnings as before.
- `python -I schema/negative_controls_v2.py`: 28 of 28 rejected for the expected reason, 4 of 4 accepted.
- 5 new sources were added to `schema/sources/`, and all 22 sources validate:
  - `src-encykorea-myeollyugwan`
  - `src-encykorea-hwaseong-seongyeok-uigwe` (relayed only)
  - `src-sillokwiki-myeollyugwan`
  - `src-sillokwiki-hwaseong`
  - `src-kim-2009-hwaseong-materials` (relayed only)

  No existing source file was changed.

## Gaps queued for library visit P6 (needs_physical_access)

| Record#gap | Question | Where |
|---|---|---|
| hwaseong-seongyeok#g001 | Start of works: 1794-01 or 02-28 (開基 of the gates?) | 화성성역의궤 권1 「時日」 |
| hwaseong-seongyeok#g002 | Do 財用/實入 give a budget of 873,517냥 and about 804,963냥 spent? | 화성성역의궤 권5·6, 부편3 |
| hwaseong-seongyeok#g003 | The day of the 낙성연 (1796-10) | 화성성역의궤 낙성연도 / 의주 |
| bongsudang-jinchan#g001 | Dishes, music and seating of the 윤2-13 banquet | 원행을묘정리의궤 권4 |
| bongsudang-jinchan#g002 | Source of the name 연희당 for the 6-18 banquet | 원행을묘정리의궤 부편 |
| nangnamheon-yangnoyeon#g001 | The 의궤's count and list of elders vs the 실록's 15 + 374 | 원행을묘정리의궤 권4 |
| geojunggi#g001 | The 의궤's crane diagrams, the name used, and the number made | 화성성역의궤 권수 |
| geojunggi#g002 | Where the "4만 냥 saved" claim comes from (여유당전서; ITKC blocked by C4) | print 여유당전서 |
| jangyongyeong#g002 | The 외영's place in the 1795 order of march | 원행을묘정리의궤 반차도 |

Non-library gaps:
- the 고종·순종실록 (data.go.kr 15053646) for 12류, 萬歲 and 崩 under the empire;
- the deaths of 단종, 연산군 and 광해군 (a re-query).

## Claims that most need the owner's review

1. **cheonse-manse#c007**: the classification of all 21 呼萬歲 articles into 6 / 4 / 9 / 2. This is the run's own
   judgment, and the 1429 ode could go in either of two groups.
2. **hung-seungha#c004**: the 1608–1659 transition (선조: quoted speech 昇遐, narration 薨; 인조: 升遐 vs 薨 by
   compilation). The "c.1608 / from 1659" framing rests on this.
3. **hung-seungha#c005** and conflict x001: 현종개수실록 writes 薨 for 효종. This is left open; why it does so is a
   specialist question.
4. **myeollyugwan#c002**: tying the Joseon 9류 to the 1403 Ming grant (legal_basis). The quote shows the grant, but
   "came from" is an inference.
5. **cheonse-manse#c008**: reading 영조's ministers as treating 萬歲 as ancient or Chinese usage (interpretation).
6. **hwaseong-seongyeok#c008**: "幾近八十萬" stored as 800,000 with the unit 냥 inferred.
7. **hwaseong-seongyeok#c004**: the disputed start day. The record states the dispute and does not pick a date.
8. **jangyongyeong#c013**: the 1793 外營 strength is an establishment on paper (節目), not a head count.
9. **geojunggi#c004** and **myeollyugwan#c006**: whether a controlled absence should stay grade D.

## How to check any claim in under a minute (the exit test)

Example: `cwl-evt-bongsudang-jinchan#c001`, "1795년 윤2월 13일(양력 1795-04-02) 정조는 화성행궁 봉수당에서 혜경궁에게 진찬을 올렸다."

1. Open `records/event/cwl-evt-bongsudang-jinchan.json` and find `"claim_id": "c001"`.
2. Read `citations[0].locator`: `wva_11902113_001`, and its `quote_original`: `○乙未/御奉壽堂, 進饌于惠慶宮。`
3. Open `https://sillok.history.go.kr/id/wva_11902113_001`. It returned HTTP 200 on 2026-12-04, with the 국역
   headline "봉수당에 나아가 혜경궁을 위해 연회를 베풀다". The 원문 on that page carries the quoted sentence.
4. Check the date: `qualifiers.when_original` gives 윤2월 (`leap_month: true`), the day 乙未, and the KASI conversion
   1795-04-02 with the returned 干支 을미(乙未).

The same three fields (locator, quote_original, when_original) are on every 실록 claim.

## Open questions for the owner (not acted on)

(The two schema questions are now tracked in `DECISIONS.md` as Q3 and Q4.)

- **Schema:** 실록 五禮 序例 articles have ids like `wda_20002016_001`, which the locator pattern
  (`_1[0-9]{2}…`) rejects. So the most direct 9류 source, 「殿下冕服 … 冕五色珠九旒」, could not be cited. The
  1403 and 1720 articles were used instead. Widening the pattern is a P1 change.
- **Schema:** grading of controlled negative results (see D above).
- **실록 KOGL credit string:** still `attribution_text: null` in `src-sillok-wonmun`. The licence (KOGL Type 1, AI
  mark) is recorded, but the exact credit line from data.go.kr was not read in P2, so none is invented here.
- **실록위키 licence:** not checked (`rights_evidence: Q`). Its quotes are kept short.

## Files

- `records/<kind>/<record_id>.json`: the 8 records.
- `review_checklist.md`: the owner's per-record checklist.
- `tools/build_index.py`: builds the 실록 JSONL index from the zip (read-only, by path).
- `tools/quote_check.py`: re-finds every quote. Usage:

  ```
  python -I dossier/tools/quote_check.py <project_root> <index.jsonl> <web_dir>
  ```
- `tools/gen_p2.py`: the generator that wrote the records. It is kept so that the counts and conversions in the
  records can be traced to code.
