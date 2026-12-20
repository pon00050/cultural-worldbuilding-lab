# Owner review packet

Generated 2026-12-07 by `dossier/tools/build_review_packet.py` from the records, `dossier/verification/` and `dossier/review_checklist.md`. **Do not edit; re-run it.** Every number below is computed from those files.

## How to approve

Read a record's section, then tell Claude `approve <record id>` (all of it) or `approve <record id> except c0xx` and Claude applies the change below and re-runs the checks. Or edit the JSON yourself.

For each approved record the change is:

1. Record level (`review` at the top of the record file): `"status": "human_reviewed"`, with today's date.
2. On each claim you checked, add `"reviewed_by": [{"name": "Yi, Jisoo", "orcid": "0009-0008-1426-605X", "role": "owner", "date": "<date>"}]`.
3. A correction is a new claim that `supersedes` the old one. Do not edit a claim in place. To reject a drafted correction, mark it `retracted` and restore the old claim's status.

**What the checker is.** An AI model checked each claim against its source. It caught every planted error it could test, but it shares a model family with the drafter. It checks that the sources say what the claim says, not that the sources are right. Your read is the human check.

## Order of review (fewest open items first)

| # | Record | Live claims | Grades A/B/C/D | Not 'supported' by the checker | Open checklist items |
|---|---|---|---|---|---|
| 1 | `cwl-evt-nangnamheon-yangnoyeon` | 7 | 7/0/0/0 | 0 | 2 |
| 2 | `cwl-evt-bongsudang-jinchan` | 6 | 6/0/0/0 | 0 | 3 |
| 3 | `cwl-grp-jangyongyeong` | 15 | 5/3/7/0 | 0 | 3 |
| 4 | `cwl-con-geojunggi` | 4 | 0/3/0/1 | 1 | 3 |
| 5 | `cwl-con-cheonse-manse` | 10 | 10/0/0/0 | 1 | 4 |
| 6 | `cwl-con-hung-seungha` | 9 | 8/1/0/0 | 0 | 5 |
| 7 | `cwl-con-myeollyugwan` | 11 | 4/5/0/2 | 2 | 3 |
| 8 | `cwl-evt-hwaseong-seongyeok` | 10 | 8/2/0/0 | 0 | 5 |

## Items that span records

- [ ] **cwl-con-cheonse-manse c004: the statement and the evidence do not quite match.** The claim says "18세기에도 **왕에게** 부르는 산호는 千歲였다". Its first quote (`wva_11902113_001`, 上拱手加額曰千歲) is the **king acclaiming his mother 혜경궁**, not courtiers acclaiming the king. Its second quote (the 양로연 elders, 呼千歲) does not name whom they acclaimed. Either reword the claim (e.g. "18세기 궁중 진찬에서도 산호는 千歲였다") or add a 정조-era quote in which courtiers acclaim the king.
- [ ] **Start with `verification/triage_2026-12-05.md`.** An independent model checked every claim against its source, and it caught every planted error it could test. It lists the claims to read closely.
- [ ] **Four corrections were applied as superseding draft claims on 2026-12-05** (owner: "proceed as per your call"; script `tools/apply_review_prep_2026-12-05.py`). Each was confirmed in the source by the main session and then passed the independent checker (`verification/followup_corrections_2026-12-05.json`). Keep or reject each. To reject one, mark it retracted and restore the old claim's status:
- [ ] cheonse-manse **c009 supersedes c004**: subjects acclaiming the king with 千歲 (1766 진연, 1794 가자자 321명), with the 1795 정조→혜경궁 quote labelled as such. Evidence search: `c004_candidates_2026-12-05.md`.
- [ ] cheonse-manse **c010 supersedes c005**: the 1392 萬歲 was on 乙未 (7월 16일) in the evening at 太祖's residence; the 壽昌宮 accession is the next day. Run 1 of the checker caught this, and run 2 missed it. The summary, conflict x001 and misconception m001 now cite c010.
- [ ] nangnamheon-yangnoyeon **c008 supersedes c003**: a 座榻 in front of the 幄次; the king stood on it at the 通禮's request (not "a chair in front of his seat").
- [ ] jangyongyeong **c016 supersedes c008**: 우리역사넷 says 장용영 paid the 1801 shortfall, not that its funds were cut.
- [ ] cheonse-manse **c011 supersedes c007**: the same 21 呼萬歲 articles (25 occurrences), now with the scope stated (dated articles; 총서·五禮 excluded) and the split given as ranges, because three close calls (the 1429 「歌聖德」, the 1475/1476 screens) could go either way. Full list: `c007_hoMansei_table_2026-12-05.md`. If you prefer a single split, choose a class for those three and supersede c011.
- [ ] **Seven new claims close four explainer gaps** (`tools/apply_gap_closures_2026-12-05.py`; evidence `gap_search_empire_deposed_2026-12-05.md`; each passed the independent checker after its wording was tightened):
- [ ] cheonse-manse **c012, c013** (closes g001): the court shouted 千歲 to 고종 in 1894 and 萬歲 at his 1897 enthronement as emperor.
- [ ] hung-seungha **c007, c008** (closes g001): deposed rulers are recorded with 卒/死 (노산군 1457, 연산군 1506, 광해군 1641). The restored 단종 gets 昇遐 in a petition quoted in an 1900 entry.
- [ ] hung-seungha **c009** (closes g002): 고종 (1919) and 순종 (1926) are recorded with **薨**, not 崩. Their 애책문 uses 昇遐. Source caveat: these 실록 were compiled by the 이왕직 under Japanese rule.
- [ ] myeollyugwan **c009, c010** (closes g001): the 1897 enthronement has 十二章袞冕 (12 emblems), and **十二旒 never appears** in 고종·순종실록. So c004/c005 ("12류 from 1897") rest on EncyKorea and 실록위키 only. A new open gap, g002, asks for the primary source (e.g. 『大韓禮典』). Decide whether c004/c005 should say so.
- [ ] **Left for you (judgment, not a confirmed error):** hwaseong-seongyeok c003. The 1794-01-15 article has `名此城曰華城`, but it also says the king had explained the name to the 領府事 the day before (`昨以華城、柳川之義, 已有諭及於領府事者`). Is "on this day he named the fortress 華城" fair?
- [ ] **Corrections drafted for the claims the 2026-12-05 check flagged** (script `tools/apply_triage_corrections_2026-12-07.py`). I re-read each cited 실록 article and confirmed the checker's point before drafting. Each new claim then passed a check by `claude-opus-5-5` (not the drafting model; files in `verification/triage_corrections_2026-12-07/`). Keep or reject each. To reject one, mark it retracted and restore the old claim's status.
- [ ] hung-seungha **c010 supersedes c001**: seven kings, 세종 to 명종, one article each. The old range ran to 선조 and said "every king", but no 선조 article was cited.
- [ ] hung-seungha **c011 supersedes c003**: all nine kings 효종 to 철종 have 昇遐 in one death article each. The old wording read as a general rule of the 사관.
- [ ] hung-seungha **c012 supersedes c004**: the 선조 上薨 is in the **광해군일기[중초본]**, not the 선조실록 (whose 內殿 하교 quote has 昇遐); the 인조 pair is 인조실록 上升遐 vs 효종실록 仁祖大王薨. The "transition period 1608–1659" is dropped from the statement because nothing cited is dated 1659.
- [ ] hung-seungha **c013 supersedes c006**: the checker's objection was that the cited rite article does not say who died. The death article of the same day (`wha_10111028_004`) does (上薨 at 辰時), so both are cited. The claim now says only what that one day shows.
- [ ] cheonse-manse **c014 supersedes c008**: the "ministers saw 萬歲 as a Chinese precedent" sentence is dropped (not in the source). The article opens with the ministers shouting 千歲 and does not say whether 古 is China or Joseon.
- [ ] geojunggi **c005 supersedes c002**: same statement and citation, qualifier corrected from 1794/1796 to 정조's reign (1776/1800), which is all the EncyKorea entry says.
- [ ] myeollyugwan **c011 (new, supersedes nothing)**: 세종실록 五禮 吉禮序例 冠冕圖 殿下冕服 says 「冕五色珠九旒, 旒各九玉」 and 「依永樂元年賜與之制」. This is the primary statement of the 9류 crown that c001 takes from EncyKorea. It was citable only after the locator pattern was widened (Q3).
- [ ] Not changed, left for you: the other claims the checker marked "partly supported" (see `verification/triage_2026-12-05.md`). I drafted corrections only where the checker named a concrete misreading or an overreach in the claim's own wording.
- [ ] The summary uses only the claims listed in `based_on_claims`, and says nothing they do not.
- [ ] Spot-check two claims with the one-minute walkthrough in `README.md`.
- [ ] Each worldbuilding item is marked interpretation, and its grade equals its weakest claim.
- [ ] The gaps marked for P6 are worth a library trip.

## 1. `cwl-evt-nangnamheon-yangnoyeon`

File: `dossier/records/event/cwl-evt-nangnamheon-yangnoyeon.json`. Record review state: `human_reviewed`.

**Summary (uses only the claims in `based_on_claims`):**

> 1795년 윤2월 14일(양력 4월 3일) 낙남헌 양로연이고, 전날 13일에는 봉수당 진찬이 있었다(c009). 노인 389명(c002)에게 노란 수건과 비단을 주고(c004), 왕이 노인을 위해 좌탑 위에 일어섰으며(c008), 노인들은 춤추며 천세를 외쳤다(c006). 왕은 이를 혜경궁의 은혜로 돌렸다(c005).

Based on: c009, c002, c008, c004, c005, c006

The checker marked every live claim 'supported'. Spot-check two (README, one-minute walkthrough).

**Open checklist items for this record:**

- [ ] c002: the 389 total (15 + 374) is the 실록 count only.
- [ ] c003: the gloss of 予當爲群老興.

**Open gaps:** g001 (library visit)

Approve with: `approve cwl-evt-nangnamheon-yangnoyeon`

## 2. `cwl-evt-bongsudang-jinchan`

File: `dossier/records/event/cwl-evt-bongsudang-jinchan.json`. Record review state: `human_reviewed`.

**Summary (uses only the claims in `based_on_claims`):**

> 1795년 윤2월 13일(양력 4월 2일) 화성행궁 봉수당에서 정조가 혜경궁에게 올린 진찬(c001). 원행 일정으로 미리 계획되었고(c004), 산호에 맞춰 정조가 '千歲'를 외쳤다(c007). 같은 해 6월 18일에는 명정전과 내전에서 혜경궁에게 진찬이 한 번 더 있었다(c008).

Based on: c001, c007, c004, c008

The checker marked every live claim 'supported'. Spot-check two (README, one-minute walkthrough).

**Open checklist items for this record:**

- [ ] c003: the gloss of 上拱手加額曰千歲 ("the king raised his clasped hands to his brow").
- [ ] c005: the 6-18 진찬 is "the second banquet". EncyKorea's 연희당 label is left to g002.
- [ ] c006: the 兕觥 reuse in 1800 is a fair outcome claim.

**Open gaps:** g001 (library visit); g002 (library visit)

Approve with: `approve cwl-evt-bongsudang-jinchan`

## 3. `cwl-grp-jangyongyeong`

File: `dossier/records/group/cwl-grp-jangyongyeong.json`. Record review state: `human_reviewed`.

**Summary (uses only the claims in `based_on_claims`):**

> 정조의 친위 군영. 실록 연혁 기사로는 1782년 30명의 번에서 시작해 1785년 장용위가 되었다(c011). 1793년 수원부가 화성이 되며 유수가 장용외사를 겸하고 병방이 장용사가 되었으며(c019), 같은 달 절목이 외영의 병력을 정했다(c013). 조정은 외영의 목적을 현륭원 호위라 했다(c014). 1802년 혁파(c015).

Based on: c011, c019, c013, c014, c015

The checker marked every live claim 'supported'. Spot-check two (README, one-minute walkthrough).

**Open checklist items for this record:**

- [ ] c011 (1785 장용위, from the 실록's own chronology) vs c002/c003 (C). Should either be ranked preferred?
- [ ] c013: the 1793 strength is an establishment on paper.
- [ ] c014 (the stated purpose, A) and c010 (the historians' reading, C) are both kept.

**Open gaps:** g001 (no visit needed); g002 (library visit)

Approve with: `approve cwl-grp-jangyongyeong`

## 4. `cwl-con-geojunggi`

File: `dossier/records/concept/cwl-con-geojunggi.json`. Record review state: `human_reviewed`.

**Summary (uses only the claims in `based_on_claims`):**

> 도르래로 무거운 물체를 드는 기구로, 정조 때 수원성곽을 쌓는 데 쓰였고 정약용의 『기중도설』에 그림이 있다(c006, c005). 서양 기계서의 영향은 추정이다(c007). 실록에는 이름이 나오지 않는다(c004).

Based on: c006, c005, c007, c004

**Claims the checker did not mark 'supported' (read these closely):**

| Claim | Grade | Checker | Problem types | Statement |
|---|---|---|---|---|
| c004 | D | cannot_verify (2026-12-05 check (Sonnet)) | other | 조선왕조실록(태조–철종)에는 擧重機·起重架·擧重架·起重機라는 말이 한 번도 나오지 않는다. 실록만으로는 거중기의 이름도 사용도 확인할 수 없다. |

**Open checklist items for this record:**

- [ ] c005 (replacing c002) and c003 rest on one EncyKorea entry (1995). Is that enough for grade B?
- [ ] c004: the absence of the name in the 실록 is worth stating at grade D.
- [ ] g002: the "4만 냥" claim stays out of the record until it is located.

**Open gaps:** g001 (library visit); g002 (library visit)

Approve with: `approve cwl-con-geojunggi`

## 5. `cwl-con-cheonse-manse`

File: `dossier/records/concept/cwl-con-cheonse-manse.json`. Record review state: `human_reviewed`.

**Summary (uses only the claims in `based_on_claims`):**

> 조선 조정의 의례에서 왕에게 부르는 산호는 千歲·千千歲였고(c001, c009), 황제 관련 의례는 萬歲였다(c002). 태조는 1397년 황제 생일에 자신에게 천세를 부르지 못하게 했다(c003). 예외는 1392년 추대 전날 저녁 태조의 사저와 1506년 반정 즉위일(c010, c006), 그리고 왕에게 바친 가요·시부(c011)다.

Based on: c001, c002, c003, c009, c010, c006, c011

**Claims the checker did not mark 'supported' (read these closely):**

| Claim | Grade | Checker | Problem types | Statement |
|---|---|---|---|---|
| c011 | A | cannot_verify (2026-12-05 follow-up (Sonnet)) | number, unsupported_inference, other | 태조–철종실록의 날짜가 있는 기사 가운데 呼萬歲가 나오는 기사는 21개(25회)이다(총서 1건과 오례 2건 제외). 분류하면 황제·명청 관련 의식과 사건 6–7건, 중국 고사·전례 인용 2–4건, 왕에게 바친 가요·시부 8–11건, 반정 즉위일 2건이다. 범위가 생기는 것은 세 기사 때문이다. 1429년 악장 「가성덕」은 왕의 연회 노래이지만 萬歲가 사대(事大) 대목에서 황제를 향하고, 14… |

**Open checklist items for this record:**

- [ ] c005 and c006: the counter-examples are the coup-day accessions (adversarial review C7 wording).
- [ ] c007: the 6 / 4 / 9 / 2 classification of the 21 呼萬歲 articles.
- [ ] c014 (replacing c008): the 1774 exchange as the source states it, with the interpretation kept out of the statement.
- [ ] m001: the column quoted under where_seen does say what is attributed to it.

Approve with: `approve cwl-con-cheonse-manse`

## 6. `cwl-con-hung-seungha`

File: `dossier/records/concept/cwl-con-hung-seungha.json`. Record review state: `human_reviewed`.

**Summary (uses only the claims in `based_on_claims`):**

> 실록의 왕 사망 기사는 시기에 따라 말이 다르다. 세종부터 명종까지 확인한 일곱 왕은 '上薨'(c010), 상왕·태상왕도 薨(c002); 효종부터 철종까지 아홉 왕은 모두 '昇遐'(c011). 선조(1608)와 인조(1649)는 어느 실록이냐에 따라 薨과 昇遐가 갈리고(c012), 편찬본에 따라 다르기도 하다(c005). 昇遐라는 말은 1469년에도 쓰였다(c013).

Based on: c010, c002, c011, c012, c005, c013

The checker marked every live claim 'supported'. Spot-check two (README, one-minute walkthrough).

**Open checklist items for this record:**

- [ ] c010, c011 (replacing c001, c003) and c002: the death-by-death reading matches the adversarial review C8 correction.
- [ ] c012 (replacing c004): the wording of the two cases, now without the "transition period" statement.
- [ ] c005 and x001: the 현종개수실록 薨 for 효종 is left open.
- [ ] m001: "period_shifted" is the right verdict for the 2026 훙서 complaint.
- [ ] m002 records the project's own corrected error.

Approve with: `approve cwl-con-hung-seungha`

## 7. `cwl-con-myeollyugwan`

File: `dossier/records/concept/cwl-con-myeollyugwan.json`. Record review state: `human_reviewed`.

**Summary (uses only the claims in `based_on_claims`):**

> 조선 국왕은 명의 사여 제도에 따른 9류 면류관을 썼고(c012, c002, c011) 이는 1720년에도 확인된다(c003). 한국민족문화대백과와 실록위키에 따르면 1897년 대한제국 선포로 황제는 12류, 황태자는 9류가 되었다(c013, c014). 실록(태조–철종)에 十二旒는 없다(c006).

Based on: c012, c002, c003, c013, c014, c006, c011

**Claims the checker did not mark 'supported' (read these closely):**

| Claim | Grade | Checker | Problem types | Statement |
|---|---|---|---|---|
| c006 | D | cannot_verify (2026-12-05 check (Sonnet)) |  | 실록(태조–철종)에는 '十二旒'가 한 번도 나오지 않는다. '九旒'는 15개 기사에 나온다. 12류는 대한제국 이후의 일이며, 고종·순종실록은 이 검색에 포함되지 않았다. |
| c010 | D | no check on file |  | 고종실록·순종실록(부록 포함)에는 '十二旒'가 나오지 않는다. 旒가 나오는 58건도 면류관의 류 수를 황제에 대해 적지 않는다. 12류 면류관의 근거는 실록 밖(예: 『대한예전』)에서 찾아야 한다. |

**Open checklist items for this record:**

- [ ] c002: "the 9류 came from the Ming grant" as legal_basis. c011 now gives the primary source for the crown itself.
- [ ] c004 and c005 (1897/1898) rest on EncyKorea and 실록위키. The primary 1897 record is gap g001.
- [ ] m001 and w001 represent the 2026 production case (failure-test row 1) correctly.

**Open gaps:** g002 (no visit needed)

Approve with: `approve cwl-con-myeollyugwan`

## 8. `cwl-evt-hwaseong-seongyeok`

File: `dossier/records/event/cwl-evt-hwaseong-seongyeok.json`. Record review state: `human_reviewed`.

**Summary (uses only the claims in `based_on_claims`):**

> 1793년 수원부가 화성으로 개명되고(c011), 1794년 1월 15일 정조는 팔달산에서 성 터를 살피며 성 이름 華城의 뜻을 설명했는데 그 뜻은 전날 이미 영부사에게 일러 두었다고 했다(c012). 착공일은 자료마다 다르다(c013). 1796년 8월 일꾼 위로(c005), 9월 10일 상전(c014), 11월 9일 의궤 원고 완성(c007). 정조는 비용을 '거의 80만'이라 했고(c008), 김균태(2009)는 예산 873,517냥, 실입 약 804.963냥(원문 표기), 부편3 약 55,734냥을 전한다(c015).

Based on: c011, c012, c013, c005, c014, c007, c008, c015

The checker marked every live claim 'supported'. Spot-check two (README, one-minute walkthrough).

**Open checklist items for this record:**

- [ ] c002 and c003: the 1793 renaming of the 府 and the 1794 naming of the 城 are kept apart.
- [ ] c004: you accept stating the start-date dispute instead of picking 1794-01 or 02-28.
- [ ] c006 and m001: "상전, not 완공" is fair to 실록위키.
- [ ] c008: storing 幾近八十萬 as 800,000 with the unit inferred.
- [ ] c009 (grade C, relayed) can stand until P6 (g002).

**Open gaps:** g001 (library visit); g002 (library visit); g003 (library visit)

Approve with: `approve cwl-evt-hwaseong-seongyeok`
