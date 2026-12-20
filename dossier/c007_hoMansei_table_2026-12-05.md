# c007 check: 呼萬歲 articles in the Sillok 원문 (태조–철종)

**Date:** 2026-12-05. **Method:** AI agent (Claude). Source: 조선왕조실록 site https://sillok.history.go.kr. Search: form POST to `/search/searchResultList.do` with `type=w` (원문), `topSearchWord=%E5%91%BC%E8%90%AC%E6%AD%B2` (呼萬歲), 50 results per page. All hits came back on one page. Each article was fetched from `/id/<article_id>`. The 원문 was taken from the second `<div class="view-text">` and the date line from `<p class="date">`. Spans are copied verbatim from the 원문, with whitespace collapsed.

## Controls and counts

- **Site total:** 원문 search returned `countW = 26` articles, and 26 result rows were parsed.
- **Known answer:** `waa_10107017_001` is present (row 2).
- **Nonsense:** `XQZJ` returned 0 (`countW = 0`, no result rows).
- **고종/순종 are not "k" ids.** In the 원문 search, 고종실록 and 순종실록 have ids starting `wza_` and `wzb_`. Ids starting "k" are 국역 ids, not reign codes. So the "w" prefix does not separate 태조–철종 from 고종/순종. Two hits are 고종/순종, are listed separately below, and are not classified.
- **태조–철종: 24 search hits.** 21 are dated daily-record articles. 3 are undated: 총서 `waa_000066` and the 五禮 entries `wda_20005001` and `wda_20005003`.
- **Occurrences of 呼萬歲 in the 원문:** 28 across the 24 태조–철종 hits. Four articles contain it twice: wda_11003019_002, wda_11106008_004, wga_10611004_001 and wia_10611027_001. **The 21 dated articles alone hold 25 occurrences**, which matches the earlier corpus count of 25 exactly. The earlier count and the claim's "21" therefore both appear to exclude 총서 and 五禮 entries. That scope was never stated, and the claim should state it.
- **Search limit:** the search matches the contiguous string 呼萬歲 only. Variants such as 呼萬萬歲, 山呼 with a break before 萬歲, 呼千歲 and 呼嵩 are not counted. The claim is about 呼萬歲, so this does not affect it.

## Table: 21 dated articles (태조–철종)

Classes: E = 황제·명청 관련 의식·사건; P = 중국 고사·전례 인용; S = 왕에게 바친 가요·시부; C = 반정 즉위일; O = other.

| # | article id | date line | verbatim span | class | reasoning |
|---|---|---|---|---|---|
| 1 | waa_10107017_001 | 태조실록1권, 태조 1년 7월 17일 丙申 1/2 기사 / 1392년 | 百官羅拜, 擊皷呼萬歲, 太祖甚恐, 無地自容。 | C | Officials acclaim 이성계 on the day he takes the throne at 수창궁. |
| 2 | wda_11003019_002 | 세종실록39권, 세종 10년 3월 19일 辛丑 2/5 기사 / 1428년 | 三舞蹈, 跪左膝三叩頭, 山呼萬歲, 山呼萬歲, 再山呼萬萬歲, | E | 예조 protocol for receiving the imperial 詔書; the 山呼 is performed toward the emperor. (2 occurrences.) |
| 3 | wda_11106008_004 | 세종실록44권, 세종 11년 6월 8일 癸未 4/6 기사 / 1429년 | 小大稽首。 偉, 三呼萬歲景何如? 事大惟謹, 永世無愆, | **E (close call; S possible)** | 樂章 《歌聖德》 for court banquets. It opens 於皇明受天命 and praises the Ming emperor and the imperial envoy. The 三呼萬歲 line sits in the 事大 stanza (惟我王盡忠誠…事大惟謹), so the acclamation is for the emperor. It is a court song, though, which is why it could be read as S. (2 occurrences, refrain.) |
| 4 | wda_11504023_001 | 세종실록60권, 세종 15년 4월 23일 丙午 1/2 기사 / 1433년 | 雖郊野之欣瞻, 爭呼萬歲; 乃都人之苦徯, 如過三秋。 | S | 歌謠 offered by 725 成均·五部 students as 세종 returns from the 온천 trip (成均五部學生…獻歌謠曰). |
| 5 | wda_13201028_002 | 세종실록127권, 세종 32년 1월 28일 甲辰 2/3 기사 / 1450년 | 再山呼曰萬萬歲。 【凡呼萬歲, 樂工、軍校齊聲應之。】 | E | Protocol for receiving an imperial 詔勅 by proxy (대리). |
| 6 | wfa_10304022_003 | 단종실록14권, 단종 3년 4월 22일 丁酉 3/4 기사 / 1455년 | 【通贊亦唱。 但搢笏爲異。 凡呼萬歲, 樂工軍校齊聲應之。】 | E | Protocol for receiving an imperial 勅. |
| 7 | wga_10402012_001 | 세조실록11권, 세조 4년 2월 12일 辛丑 1/4 기사 / 1458년 | 勳臣卜日請上壽, 奉觴爭呼萬歲祈。 祥烟繞繚仙樂動, | S | A meritorious subject's poem answering 세조's own verse at the 仲朔宴; it toasts the king. |
| 8 | wga_10611004_001 | 세조실록22권, 세조 6년 11월 4일 丙子 1/3 기사 / 1460년 | 無小無大, 士女雲靄, 爭呼萬歲。 臣輩皤皤, 獲覩光華, | S | 歌謠 offered by 耆老, students and others at 남대문 on the king's return. (2 occurrences.) |
| 9 | wga_11003021_001 | 세조실록32권, 세조 10년 3월 21일 甲戌 1/1 기사 / 1464년 | 桃結千年仙露浥, 山呼萬歲綵雲連。 梨園偏荷韶光被, | S | 歌謠 offered by 耆老 김말 and others on the king's return to the capital. |
| 10 | wga_11109013_002 | 세조실록37권, 세조 11년 9월 13일 丁巳 2/3 기사 / 1465년 | 一結千年仙顆熟, 三呼萬歲綵山鮮。 笙歌長奉瑤池宴, | S | 歌謠 offered by 耆老 최윤해 and 儒生 고세봉. |
| 11 | wia_10611027_001 | 성종실록61권, 성종 6년 11월 27일 壬申 1/1 기사 / 1475년 | 宋 康王帖玄碩圭詩曰: 長夜酣歌宮漏催, 傳呼萬歲響如雷。 | **P (close call; S possible)** | Ministers' poems for a screen warning against bad rulers. The 萬歲 is shouted for 宋 康王, a negative Chinese example, so the passage cites Chinese history as admonition. The genre is poems presented to the king. (2 occurrences, the second for the same ruler.) |
| 12 | wia_10701010_001 | 성종실록63권, 성종 7년 1월 10일 乙卯 1/5 기사 / 1476년 | 鶴髮餘齡瞻盛事, 山呼萬歲獻瑤觴。 成均館生員梁芝孫等歌謠曰: | S | 歌謠 offered by 耆老, students and 妓 on the king's return to the palace. |
| 13 | wia_10710021_008 | 성종실록72권, 성종 7년 10월 21일 辛卯 8/8 기사 / 1476년 | 召玄禮等入視之, 軍士皆呼萬歲, 始整部伍爲行計。 | P (mild close call) | Screens 明君屛·先明後暗君屛 offered by 박효원 and others. The 呼萬歲 is in the prose narrative of 唐 玄宗 at 馬嵬驛, not in a poem to the king. It is Chinese history cited for admonition. |
| 14 | wia_11808005_002 | 성종실록206권, 성종 18년 8월 5일 壬申 2/5 기사 / 1487년 | 皆呼萬歲之慶, 僉曰: "吾王之澤也。" 齊上手而陳賀, | S | 喜雨賦 offered by 형조 정랑 유양춘; the people credit the rain to the king. |
| 15 | wia_11901122_001 | 성종실록212권, 성종 19년 윤1월 22일 丁亥 1/1 기사 / 1488년 | 其女妓歌謠曰: "禮重五推, 示下民以嗣以續; 嵩呼萬歲, | S | 女妓 歌謠 offered after the king's 先農 rite. |
| 16 | wka_10109002_001 | 중종실록1권, 중종 1년 9월 2일 戊寅 1/6 기사 / 1506년 | 故玆敎示, 想宜知悉。" 庭臣咸呼萬歲, 歡聲雷騰。 | C | 중종반정. The court acclaims the new king after his accession 敎書 is proclaimed. |
| 17 | wna_12912007_004 | 선조실록83권, 선조 29년 12월 7일 己巳 4/6 기사 / 1596년 | 率衆行五拜三叩頭禮, 件件頭項, 習華音, 呼萬歲, 望闕謝恩, | E | 沈 遊擊's report: Hideyoshi's men perform the Ming investiture rite and shout 萬歲 toward the emperor. |
| 18 | woa_11404018_002 | 광해군일기[중초본]60권, 광해 14년 4월 18일 壬午 2/14 기사 / 1622년 | 故勅。 (天啓元年八月十七日)" (○ 頒詔呼萬歲。 王曰: "先後欽賜, | E | 萬歲 is shouted when the Ming 詔 is proclaimed, in the presence of the Ming 監軍. |
| 19 | wpa_12205023_003 | 인조실록45권, 인조 22년 5월 23일 庚戌 3/4 기사 / 1644년 | 九王入城, 都民燃香拱手, 至有呼萬歲者。 | E | 소현세자's dispatch: Beijing residents acclaim the Qing prince 九王 (Dorgon) as he enters the city, a Ming–Qing transition event. |
| 20 | wua_15001002_002 | 영조실록122권, 영조 50년 1월 2일 丙辰 2/3 기사 / 1774년 | 上曰: "殿上豈有呼嵩之事?" 大臣以古有殿上, 皆呼萬歲仰對。 | P | Ministers answer the king's objection by citing ancient precedent (古有殿上皆呼萬歲). |
| 21 | wva_11610020_001 | 정조실록36권, 정조 16년 10월 20일 乙酉 1/3 기사 / 1792년 | 秉模曰: "前古帝王有盛擧, 殿上輒呼萬歲。 今日御射之多獲, | P | 이병모 cites the practice of earlier emperors to frame 정조's archery result. |

### Undated 태조–철종 hits outside the 21 (not part of the claim's count)

| article id | date line | verbatim span | class | reasoning |
|---|---|---|---|---|
| waa_000066 | 태조실록1권, 총서 66번째기사 | 退而大作軍樂, 陳儺戱, 軍士皆呼萬歲, 獻首級山積。 | O | Pre-dynasty: soldiers cheer after 이성계's victory over 倭寇. This is neither a rite nor a coup-day accession. |
| wda_20005001 | 세종실록 132권, 五禮 嘉禮儀式 正至及聖節望闕行禮儀 | 【通贊亦唱, 凡呼萬歲, 樂工、軍校齊聲應之。】 | E | 望闕禮 performed toward the emperor on New Year, the winter solstice and his birthday. |
| wda_20005003 | 세종실록 132권, 五禮 嘉禮儀式 迎詔書儀 | 【通贊亦唱, 凡呼萬歲, 樂工軍校, 齊聲應之】 | E | Rite for receiving an imperial 詔書. |

### 고종/순종 hits (listed, not classified)

- wza_13410012_001: 고종실록36권, 고종 34년 10월 12일 (1897), the 황제 enthronement (2 occurrences).
- wzb_10207005_001: 순종실록3권, 순종 2년 7월 5일 (1909), the 刈麥 rite (1 occurrence).

## Totals vs the claim

| class | claim | this table (strict) | genre reading of #3 |
|---|---|---|---|
| E 황제·명청 | 6 | 7 | 6 |
| P 중국 고사·전례 | 4 | 4 | 4 |
| S 가요·시부 | 9 | 8 | 9 |
| C 반정 즉위일 | 2 | 2 | 2 |
| total articles | 21 | 21 | 21 |

The article set reproduces exactly: 21 dated 태조–철종 articles holding 25 occurrences. The claim's 6/4/9/2 is reproduced if #3 (wda_11106008_004, the 《歌聖德》 樂章) is counted as a song (S). Under the brief's definition of E ("the acclamation is for the Chinese emperor"), #3 belongs in E, which gives **7/4/8/2**.

## Verdict

**Corrected counts, narrowly.** The 21-article set and both coup-day articles are confirmed. The split hinges on one article. Using the stated class definitions, the counts are **E 7 / P 4 / S 8 / C 2**. The claim's 6/4/9/2 holds only if a court 樂章 praising the Ming emperor is counted as an ode to the king.

Before the public deposit, the claim should do one of two things. It can say "7/4/8/2". Or it can keep 6/4/9/2 and note that the 1429 《歌聖德》 樂章 is counted as a song even though its 萬歲 is addressed to the emperor. Either way, it should state the scope: dated daily-record articles only, excluding 총서 and 五禮 (3 more hits).

**Other close calls:** #11 (wia_10611027_001) and #13 (wia_10710021_008) are counted as P because the 萬歲 belongs to a Chinese ruler in admonitory history, but both are texts presented to the king. If they moved to S, P would drop to 2. The claim's P = 4 depends on treating them as P.
