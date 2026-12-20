# Gap search: empire-era regalia, acclamation, imperial and deposed-ruler deaths (2026-12-05)

**Date and method.** 2026-12-05. AI agent (Claude), working alone with a script. Site: 조선왕조실록 at https://sillok.history.go.kr. The agent sent the 원문 search (`type=w`) as a POST to `/search/searchResultList.do`, read every result page at 50 hits per page, and kept only 원문 article ids (prefix `w`). It then fetched each article from `/id/<article_id>`. The 원문 is the second `<div class="view-text">` and the date line is `<p class="date">`. 고종실록 ids begin `wza_`, 순종실록 `wzb_` and 순종실록부록 `wzc_`. itkc.or.kr was not used.

**Strings searched.** 上薨, XQZJ (controls); 十二旒, 冕十二旒, 十二旒冕, 旒十二, 十二旒袞冕, 旒冕, 旒, 冕旒, 袞冕, 十二章, 冕服, 九旒, 平天冠, 通天冠 (gap 1); 萬歲, 呼萬歲, 山呼萬歲, 萬萬歲, 山呼, 千歲, 呼千歲, 千千歲 (gap 2); 昇遐, 昇遐于, 崩, 賓天, 上薨, 太皇帝薨, 薨去, 咸寧殿, 大造殿, 德壽宮, 昌德宮 (gap 3); 自縊而卒, 魯山君, 魯山君卒, 燕山君, 燕山君卒, 燕山君以疫死, 以疫死, 光海君, 光海君卒, 光海卒, 光海君死, 李琿, 廢主卒 (gap 4).

**Instrument note.** The site does not render some hits in the result list. The ones seen were all in 세종실록 (for 千千歲, 27 hits are counted in 세종 but only 10 are listed). The agent therefore checked, for each term, that the site's 고종/순종 category count equals the number of `wza_/wzb_/wzc_` ids it retrieved. The two counts matched for every term used below: 山呼 11=11, 千歲 28=28, 萬歲 36=36, 旒 58=58, 昇遐 and 崩 for 순종부록 5=5 and 8=8.

## Controls

| Control | Search string | Expected | Result |
|---|---|---|---|
| Known answer | 上薨 | hits in 태조–철종, including 세종's death | 14 원문 hits. The first is wda_13202017_001 (세종 32년 2월 17일): "上薨于永膺大君第東別宮" |
| Nonsense | XQZJ | 0 | 0 hits |

The instrument finds the known answer and returns nothing for nonsense, so the negatives below can be read as real absences under these strings.

## Gap 1 — 12-tassel crown (十二旒) at or after the 1897 enthronement (myeollyugwan g001)

| Article id | Date line | Verbatim 원문 span | What it shows |
|---|---|---|---|
| wza_13410012_001 | 고종실록36권, 고종 34년 10월 12일 陽曆 1/3 기사 / 1897년 대한 광무(光武) 1년 | 群臣扶擁, 至卽位壇, 金椅上坐。 舜澤進十二章袞冕, 加于聖躬, 仍奉進璽寶。 | At the 1897 enthronement 심순택 presents a **12-章 (12-emblem) 袞冕**. The number given is 12 章 (emblems on the robe), not 12 旒 (tassels). |

Negative evidence (원문 hit counts): 十二旒 0, 冕十二旒 0, 十二旒冕 0, 旒十二 0, 十二旒袞冕 0, 九旒 0 in 고종/순종 (16 hits, all 태종–순조). 旒 gives 372 hits in all, 58 of them in 고종/순종/부록. Every one of those 58 was read in the result list. They are the metaphor 綴旒 ("hanging by a thread"), 冕旒 in the 1882 왕세자 관례, an Italian 冕旒寶星 decoration (1884), and rhetorical 凝旒/垂旒/珠旒. None of them gives a tassel count for the emperor's crown. 冕服 has 9 고종 hits and 袞冕 has 4 고종 hits plus 1 in 부록, and none of them states 旒.

**Answer:** not found under these searches. The 실록 records 十二章袞冕 at the 1897 enthronement (wza_13410012_001), which implies imperial-rank 冕服 but does not say 12 旒. A source such as 《大韓禮典》 would be needed for the tassel count. That source is not in the 실록 corpus and was not searched.

## Gap 2 — when 萬歲 became the acclamation to the Korean ruler (cheonse-manse g001)

| Article id | Date line | Verbatim 원문 span | What it shows |
|---|---|---|---|
| wza_12909024_001 | 고종실록29권, 고종 29년 9월 24일 己酉 1/1 기사 / 1892년 조선 개국(開國) 501년 | 王世子以下宗親、文武百官三叩頭山呼千歲, 樂作, 王世子就位 | In 1892 (외진찬) the court shouts **千歲** to 고종 as king. |
| wza_13102007_001 | 고종실록31권, 고종 31년 2월 7일 甲寅 1/4 기사 / 1894년 조선 개국(開國) 503년 | 王世子及在位者三叩頭山呼千歲, 再山呼千千歲, 軒架作洛陽春。 | As late as February 1894 the acclamation is still 千歲 / 千千歲. |
| wza_13410012_001 | 고종실록36권, 고종 34년 10월 12일 陽曆 1/3 기사 / 1897년 대한 광무(光武) 1년 | 舜澤率百官鞠躬, 三舞蹈, 三叩頭, 山呼萬歲, 山呼萬歲, 再山呼萬萬歲。 | **This is the first 萬歲 shouted to 고종, at the moment he becomes emperor** (12 October 1897). |
| wza_13809008_001 | 고종실록41권, 고종 38년 9월 8일 陽曆 1/1 기사 / 1901년 대한 광무(光武) 5년 | 贊儀唱山呼, 皇太子以下曰: "萬歲。" 再山呼曰: "萬萬歲。" | The 1901 court banquet repeats the 1894 banquet formula with 萬歲 in place of 千歲. |
| wzb_10207005_001 | 순종실록3권, 순종 2년 7월 5일 陽曆 1/3 기사 / 1909년 대한 융희(隆熙) 3년 | 奉進刈麥器於御前, 官民一同, 嵩呼萬歲! | 萬歲 is shouted to 순종 as emperor in 1909, at the royal barley harvest. |

Negative check: 萬歲 has 32 hits in 고종실록. The agent read all 18 that fall before wza_13410012_001. They are literary uses (太平萬歲之業, 千秋萬歲 as a song title or wish, 萬歲長春 in a 樂章, 千萬歲之壽), and none is a 萬歲 shout to the king. 呼萬歲 gives only wza_13410012_001 and wzb_10207005_001 in 고종/순종. 山呼萬歲 has exactly one 고종 hit, wza_13410012_001.

**Answer:** In the 실록, 萬歲 replaces 千歲 at the 1897 enthronement (wza_13410012_001, 고종 34년 10월 12일). The last recorded 千歲 shouts to 고종 are in 1892 and February 1894 (wza_12909024_001, wza_13102007_001).

## Gap 3 — verb used for the deaths of 고종 (1919) and 순종 (1926) (hung-seungha g002)

| Article id | Date line | Verbatim 원문 span | What it shows |
|---|---|---|---|
| wzc_11201021_002 | 순종실록부록10권, 순종 12년 1월 21일 陽曆 2/2 기사 / 1919년 일본 대정(大正) 8년 | 卯時。 太王殿下薨于德壽宮之咸寧殿。 翌日, 復。 | The death-day entry for 고종 uses **薨** and calls him 太王殿下. |
| wzc_11201027_004 | 순종실록부록10권, 순종 12년 1월 27일 陽曆 4/10 기사 / 1919년 일본 대정(大正) 8년 | 勅令第九號, 大勳位李太王薨去에 對야 特히 國葬을 行홈。 | The Japanese imperial ordinance uses **薨去** (Japanese peerage usage) and calls him 大勳位李太王. |
| wzc_11203004_003 | 순종실록부록10권, 순종 12년 3월 4일 陽曆 3/5 기사 / 1919년 일본 대정(大正) 8년 | 英毅弘休壽康大王, 昇遐于慶運宮之咸寧殿。 | 고종's 哀冊文 uses **昇遐**. |
| wzc_11203004_004 | 순종실록부록10권, 순종 12년 3월 4일 陽曆 4/5 기사 / 1919년 일본 대정(大正) 8년 | 我壽康大王, 以戊午十二月二十日卯時, 禮陟于慶運宮之咸寧殿, 壽六十有七。 | 고종's 行狀 uses **禮陟**, dated by the lunar calendar. |
| wza_10012013_002 | 고종실록1권, 고종 즉위년 12월 13일 乙酉 2/17 기사 / 1863년 청 동치(同治) 2년 | 大正八年一月二十一日 昇遐于德壽宮之咸寧殿。 | The 총서 of 고종실록 uses **昇遐**, dated by the Japanese era 大正. |
| wzc_11904025_001 | 순종실록부록17권, 순종 19년 4월 25일 陽曆 1/2 기사 / 1926년 일본 대정(大正) 15년 | 二十五日。 卯時, 薨于昌德宮之大造殿。 翌日復。 | The death-day entry for 순종 uses **薨**. |
| wzc_11904026_004 | 순종실록부록17권, 순종 19년 4월 26일 陽曆 4/9 기사 / 1926년 일본 대정(大正) 15년 | 勅令第八十七號, 大勳位李王薨去에 對야 特히 國葬으로 行다。 | The ordinance uses **薨去** and calls him 大勳位李王. |
| wzc_11906011_004 | 순종실록부록17권, 순종 19년 6월 11일 陽曆 4/6 기사 / 1926년 일본 대정(大正) 15년 | 皇兄純宗文溫武寧敦仁誠孝皇帝昇遐于昌德宮之大造殿。 | 순종's 哀冊文 uses **昇遐** and calls him 皇帝. |
| wzb_000 | 순종실록1권, 총서 | 十五年四月二十五日 【丙寅三月十四日甲申】 , 昇遐于昌德宮之大造殿 | The 총서 of 순종실록 uses **昇遐**. |

Negative check: 崩 does not appear for 고종 or 순종 themselves in the 부록 (its 8 부록 hits are for the Japanese emperor and empress dowager (崩御) and for 哲宗崩, 明成太皇后崩 and 翼皇后崩). 賓天 has 0 hits in 고종/순종. 太皇帝薨 has 0 hits.

**Answer:** The daily 부록 entries for both deaths use **薨** (wzc_11201021_002, wzc_11904025_001), and the Japanese notices use 薨去. The commemorative texts (총서, 哀冊文, 誌文/行狀) use **昇遐** or **禮陟**. **崩** is never used for either man. By contrast, the 실록 does use 崩 for 明憲太后 in 1904 ("明憲太后崩。", wza_14101002_005, 고종실록44권, 고종 41년 1월 2일).

## Gap 4 — recorded deaths of the deposed rulers 단종, 연산군 and 광해군 (hung-seungha g001)

| Article id | Date line | Verbatim 원문 span | What it shows |
|---|---|---|---|
| wga_10310021_002 | 세조실록9권, 세조 3년 10월 21일 辛亥 2/2 기사 / 1457년 명 천순(天順) 1년 | 命玹壽處絞, 餘竝勿論。 復請禁防瓔等, 允之。 魯山聞之, 亦自縊而卒, 以禮葬之。 | 단종 is called 魯山 and the verb is **自縊而卒** ("hanged himself and died"). |
| wka_10111008_002 | 중종실록1권, 중종 1년 11월 8일 癸未 2/2 기사 / 1506년 명 정덕(正德) 1년 | 喬桐守直將金良弼、軍官具世璋來啓曰: "初六日燕山君, 因疫疾而死。 | The verb for 연산군 is **死** ("因疫疾而死"), in a guard's report. The court then rules "喪事, 宜用王子君禮". |
| wka_10112012_006 | 중종실록1권, 중종 1년 12월 12일 丙辰 6/6 기사 / 1506년 명 정덕(正德) 1년 | 卒燕山君墳墓, 令所在官, 俗節致祭。 | In the follow-up order 연산군 is "卒燕山君" ("the late 연산군"). |
| wpa_11907010_001 | 인조실록42권, 인조 19년 7월 10일 甲申 1/3 기사 / 1641년 명 숭정(崇禎) 14년 | 光海君以是月初一日乙亥, 卒于濟州圍內, 年六十七。 訃聞, 上輟朝三日。 | The verb for 광해군 is **卒**. |
| wza_13705011_003 | 고종실록40권, 고종 37년 5월 11일 陽曆 3/3 기사 / 1900년 대한 광무(光武) 4년 | 丁丑十月, 端廟昇遐, 邑宰與從人畏懼, 莫敢收斂, | Contrast: after his restoration, 단종 (端廟) is given **昇遐** in a 1900 고종-era text. |

Phrase searches that returned 0 (the deaths were found through name searches instead): 魯山君卒 0, 燕山君卒 0, 燕山君以疫死 0, 光海君卒 0, 光海君死 0, 廢主卒 0. 以疫死 gave 2 hits, both in 영조, both irrelevant. 光海卒 gave 1 irrelevant hit (1643).

**Answer:** None of the three is given a royal death verb. The records use 自縊而卒 for 단종 (1457), 死 for 연산군 (1506, later "卒燕山君") and 卒 for 광해군 (1641), and none uses 薨, 昇遐 or 崩. 단종 receives 昇遐 only in texts written after his restoration.

## Source caveat

고종실록 and 순종실록 (with 순종실록부록) were compiled in 1927–1935 under the 이왕직 (李王職), during the Japanese colonial period, with Japanese supervision. Historians treat them with caution, and they are not counted among the traditionally compiled 조선왕조실록 proper. The verbs in gap 3 in particular (薨 and 薨去 for 고종/순종, against 昇遐 in the ritual texts) reflect that compilation context. All findings above come from AI-run searches of the site's 원문 text and have not yet been checked by a human against the 영인본.
