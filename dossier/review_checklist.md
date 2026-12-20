# Owner review checklist: demo dossier v0.1

> **Review completed 2026-12-07.** Every dossier record is `human_reviewed`. The items below are kept as the record of what was checked. Many were
> resolved by superseding claims; `owner_review_log_2026-12.md` lists each approval, which records were walked through with the owner and which were
> approved on Claude's recommendations at the owner's instruction, and each record's `review.notes` says what changed.

When you approve a record, set its `review.status` to `human_reviewed`, add a `reviewed_by` entry to the claims you
checked, and note any correction as a new claim with `supersedes`. Do not edit a claim in place.

## Found by the main session's read of the full 千歲/萬歲 record (2026-12-04)
- [ ] **cwl-con-cheonse-manse c004: the statement and the evidence do not quite match.** The claim says "18세기에도
      **왕에게** 부르는 산호는 千歲였다". Its first quote (`wva_11902113_001`, 上拱手加額曰千歲) is the **king
      acclaiming his mother 혜경궁**, not courtiers acclaiming the king. Its second quote (the 양로연 elders, 呼千歲)
      does not name whom they acclaimed. Either reword the claim (e.g. "18세기 궁중 진찬에서도 산호는 千歲였다") or add
      a 정조-era quote in which courtiers acclaim the king.

## Prepared for this review (2026-12-05)
- [ ] **Start with `verification/triage_2026-12-05.md`.** An independent model checked every claim against its source,
      and it caught every planted error it could test. It lists the claims to read closely.
- [ ] **Four corrections were applied as superseding draft claims on 2026-12-05** (owner: "proceed as per your call";
      script `tools/apply_review_prep_2026-12-05.py`). Each was confirmed in the source by the main session and then
      passed the independent checker (`verification/followup_corrections_2026-12-05.json`). Keep or reject each. To
      reject one, mark it retracted and restore the old claim's status:
  - [ ] cheonse-manse **c009 supersedes c004**: subjects acclaiming the king with 千歲 (1766 진연, 1794 가자자 321명),
        with the 1795 정조→혜경궁 quote labelled as such. Evidence search: `c004_candidates_2026-12-05.md`.
  - [ ] cheonse-manse **c010 supersedes c005**: the 1392 萬歲 was on 乙未 (7월 16일) in the evening at 太祖's
        residence; the 壽昌宮 accession is the next day. Run 1 of the checker caught this, and run 2 missed it.
        The summary, conflict x001 and misconception m001 now cite c010.
  - [ ] nangnamheon-yangnoyeon **c008 supersedes c003**: a 座榻 in front of the 幄次; the king stood on it at the
        通禮's request (not "a chair in front of his seat").
  - [ ] jangyongyeong **c016 supersedes c008**: 우리역사넷 says 장용영 paid the 1801 shortfall, not that its funds were cut.
  - [ ] cheonse-manse **c011 supersedes c007**: the same 21 呼萬歲 articles (25 occurrences), now with the scope stated
        (dated articles; 총서·五禮 excluded) and the split given as ranges, because three close calls (the 1429 「歌聖德」, the
        1475/1476 screens) could go either way. Full list: `c007_hoMansei_table_2026-12-05.md`. If you prefer a single
        split, choose a class for those three and supersede c011.
- [ ] **Seven new claims close four explainer gaps** (`tools/apply_gap_closures_2026-12-05.py`; evidence
      `gap_search_empire_deposed_2026-12-05.md`; each passed the independent checker after its wording was tightened):
  - [ ] cheonse-manse **c012, c013** (closes g001): the court shouted 千歲 to 고종 in 1894 and 萬歲 at his 1897
        enthronement as emperor.
  - [ ] hung-seungha **c007, c008** (closes g001): deposed rulers are recorded with 卒/死 (노산군 1457, 연산군 1506, 광해군 1641).
        The restored 단종 gets 昇遐 in a petition quoted in an 1900 entry.
  - [ ] hung-seungha **c009** (closes g002): 고종 (1919) and 순종 (1926) are recorded with **薨**, not 崩. Their 애책문
        uses 昇遐. Source caveat: these 실록 were compiled by the 이왕직 under Japanese rule.
  - [ ] myeollyugwan **c009, c010** (closes g001): the 1897 enthronement has 十二章袞冕 (12 emblems), and **十二旒 never
        appears** in 고종·순종실록. So c004/c005 ("12류 from 1897") rest on EncyKorea and 실록위키 only. A new open
        gap, g002, asks for the primary source (e.g. 『大韓禮典』). Decide whether c004/c005 should say so.
- [ ] **Left for you (judgment, not a confirmed error):** hwaseong-seongyeok c003. The 1794-01-15 article has
      `名此城曰華城`, but it also says the king had explained the name to the 領府事 the day before (`昨以華城、柳川之義,
      已有諭及於領府事者`). Is "on this day he named the fortress 華城" fair?

## Prepared for this review (2026-12-07)
- [ ] **Corrections drafted for the claims the 2026-12-05 check flagged** (script `tools/apply_triage_corrections_2026-12-07.py`).
      I re-read each cited 실록 article and confirmed the checker's point before drafting. Each new claim then passed a
      check by `claude-opus-5-5` (not the drafting model; files in `verification/triage_corrections_2026-12-07/`).
      Keep or reject each. To reject one, mark it retracted and restore the old claim's status.
  - [ ] hung-seungha **c010 supersedes c001**: seven kings, 세종 to 명종, one article each. The old range ran to 선조
        and said "every king", but no 선조 article was cited.
  - [ ] hung-seungha **c011 supersedes c003**: all nine kings 효종 to 철종 have 昇遐 in one death article each. The old
        wording read as a general rule of the 사관.
  - [ ] hung-seungha **c012 supersedes c004**: the 선조 上薨 is in the **광해군일기[중초본]**, not the 선조실록 (whose
        內殿 하교 quote has 昇遐); the 인조 pair is 인조실록 上升遐 vs 효종실록 仁祖大王薨. The "transition period
        1608–1659" is dropped from the statement because nothing cited is dated 1659.
  - [ ] hung-seungha **c013 supersedes c006**: the checker's objection was that the cited rite article does not say
        who died. The death article of the same day (`wha_10111028_004`) does (上薨 at 辰時), so both are cited. The
        claim now says only what that one day shows.
  - [ ] cheonse-manse **c014 supersedes c008**: the "ministers saw 萬歲 as a Chinese precedent" sentence is dropped (not in
        the source). The article opens with the ministers shouting 千歲 and does not say whether 古 is China or Joseon.
  - [ ] geojunggi **c005 supersedes c002**: same statement and citation, qualifier corrected from 1794/1796 to 정조's
        reign (1776/1800), which is all the EncyKorea entry says.
- [ ] myeollyugwan **c011 (new, supersedes nothing)**: 세종실록 五禮 吉禮序例 冠冕圖 殿下冕服 says 「冕五色珠九旒, 旒各九玉」
      and 「依永樂元年賜與之制」. This is the primary statement of the 9류 crown that c001 takes from EncyKorea. It was
      citable only after the locator pattern was widened (Q3).
- [ ] Not changed, left for you: the other claims the checker marked "partly supported" (see
      `verification/triage_2026-12-05.md`). I drafted corrections only where the checker named a concrete misreading or an
      overreach in the claim's own wording.

## For every record
- [ ] The summary uses only the claims listed in `based_on_claims`, and says nothing they do not.
- [ ] Spot-check two claims with the one-minute walkthrough in `README.md`.

The claims the build run flagged as most needing review are listed in `p2_build_record_2026-12-04.md`.
- [ ] Each worldbuilding item is marked interpretation, and its grade equals its weakest claim.
- [ ] The gaps marked for P6 are worth a library trip.

## cwl-evt-hwaseong-seongyeok (화성 성역)
- [ ] c002 and c003: the 1793 renaming of the 府 and the 1794 naming of the 城 are kept apart.
- [ ] c004: you accept stating the start-date dispute instead of picking 1794-01 or 02-28.
- [ ] c006 and m001: "상전, not 완공" is fair to 실록위키.
- [ ] c008: storing 幾近八十萬 as 800,000 with the unit inferred.
- [ ] c009 (grade C, relayed) can stand until P6 (g002).

## cwl-evt-bongsudang-jinchan (봉수당 진찬)
- [ ] c003: the gloss of 上拱手加額曰千歲 ("the king raised his clasped hands to his brow").
- [ ] c005: the 6-18 진찬 is "the second banquet". EncyKorea's 연희당 label is left to g002.
- [ ] c006: the 兕觥 reuse in 1800 is a fair outcome claim.

## cwl-evt-nangnamheon-yangnoyeon (낙남헌 양로연)
- [ ] c002: the 389 total (15 + 374) is the 실록 count only.
- [ ] c003: the gloss of 予當爲群老興.

## cwl-con-geojunggi (거중기)
- [ ] c005 (replacing c002) and c003 rest on one EncyKorea entry (1995). Is that enough for grade B?
- [ ] c004: the absence of the name in the 실록 is worth stating at grade D.
- [ ] g002: the "4만 냥" claim stays out of the record until it is located.

## cwl-grp-jangyongyeong (장용영, upgraded)
- [ ] c011 (1785 장용위, from the 실록's own chronology) vs c002/c003 (C). Should either be ranked preferred?
- [ ] c013: the 1793 strength is an establishment on paper.
- [ ] c014 (the stated purpose, A) and c010 (the historians' reading, C) are both kept.

## cwl-con-myeollyugwan (冕旒冠)
- [ ] c002: "the 9류 came from the Ming grant" as legal_basis. c011 now gives the primary source for the crown itself.
- [ ] c004 and c005 (1897/1898) rest on EncyKorea and 실록위키. The primary 1897 record is gap g001.
- [ ] m001 and w001 represent the 2026 production case (failure-test row 1) correctly.

## cwl-con-cheonse-manse (千歲 / 萬歲)
- [ ] c005 and c006: the counter-examples are the coup-day accessions (adversarial review C7 wording).
- [ ] c007: the 6 / 4 / 9 / 2 classification of the 21 呼萬歲 articles.
- [ ] c014 (replacing c008): the 1774 exchange as the source states it, with the interpretation kept out of the statement.
- [ ] m001: the column quoted under where_seen does say what is attributed to it.

## cwl-con-hung-seungha (薨 / 昇遐)
- [ ] c010, c011 (replacing c001, c003) and c002: the death-by-death reading matches the adversarial review C8 correction.
- [ ] c012 (replacing c004): the wording of the two cases, now without the "transition period" statement.
- [ ] c005 and x001: the 현종개수실록 薨 for 효종 is left open.
- [ ] m001: "period_shifted" is the right verdict for the 2026 훙서 complaint.
- [ ] m002 records the project's own corrected error.
