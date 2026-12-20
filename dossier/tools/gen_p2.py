"""Build P2 dossier records. python -I gen_p2.py <project_root> <kasi_dir>"""
import sys, json, copy
from pathlib import Path

ROOT = Path(sys.argv[1]); KASI = Path(sys.argv[2])
RUN = "20261204-p2-dossier"
QRUN = "20261204-p2-quotecheck"
NOW = "2026-12-04T20:10:00+09:00"
DAY = "2026-12-04"
GEN = {"model": "claude-opus-5-5", "provider": "Anthropic", "date": DAY}
S = "src-sillok-wonmun"
CORPUS = "조선왕조실록 원문 bulk XML (태조–철종), 380,974 level5 articles"
RULE = "substring in the article's 한문 paragraph text (원주 included), headlines excluded; one article counted once"
CTRL_K = {"query": "華城 (expected 338 occurrences / 225 articles, as in the failure test)", "hit_count": 225}
CTRL_N = {"query": "XQZJ", "hit_count": 0}


def prov():
    return {"agent_role": "extraction", "agent_type": "software", "generated_by": GEN, "run_id": RUN, "created_at": NOW}


def ver(sillok=True):
    note = ("Mechanical check in a separate step: every 실록 quote_original was re-found verbatim in the cited article of the bulk XML "
            "(tools/quote_check). Same model and session, so this checks the quote, not the interpretation.") if sillok else \
           ("Mechanical check in a separate step: the quoted sentence was re-found verbatim in the locally stripped page text. "
            "Same model and session; not independent verification.")
    return {"verifier_type": "agent", "verified_on": DAY, "run_id": QRUN,
            "independent_of": {"extraction_run_id": RUN, "used_different_source": False, "note": note}}


def sil(aid, quote, tr=None, supports="supports"):
    c = {"source_id": S, "locator": aid, "locator_type": "sillok_article_id", "quote_original": quote,
         "quote_rights": {"content_layer": "original_text", "excerpt_chars": len(quote)},
         "read_method": "full_text", "supports": supports, "accessed": DAY}
    if tr:
        c["quote_translation"] = tr; c["translation_by"] = "agent"
    return c


def web(src, quote, loc=None, supports="supports", rm="full_text", relayed=None):
    c = {"source_id": src, "quote_original": quote,
         "quote_rights": {"content_layer": "secondary_text", "excerpt_chars": len(quote)},
         "read_method": rm, "supports": supports, "accessed": DAY}
    if loc:
        c["locator"] = loc; c["locator_type"] = "section"
    if relayed:
        c["relayed_from"] = relayed
    return c


def claim(cid, field, stmt, grade, conf, cits, status="fact", rank="normal", lang="ko", **kw):
    c = {"claim_id": cid, "field": field, "statement": stmt, "statement_lang": lang, "status": status,
         "evidence_grade": grade, "confidence": conf, "rank": rank, "citations": cits,
         "verification": ver(any(x["source_id"] == S for x in cits)) if cits and all(x["read_method"] == "full_text" for x in cits) else {"verifier_type": "none"},
         "provenance": prov(), "review": {"status": "draft", "notes": kw.pop("note", "Drafted in P2; awaiting owner review.")}}
    c.update(kw)
    return c


def kasi(y, m, d, leap):
    f = KASI / f"kasi_{y}{m:02d}{d:02d}.json"
    arr = json.loads(f.read_text(encoding="utf-8"))
    for e in arr:
        if (e["LUNC_LEAP_MM"] == "윤") == leap:
            return e
    raise SystemExit(f"no KASI entry {y}-{m}-{d} leap={leap}")


def lunar(text, reign, y, m, d, leap, ganji, aid=None, convert=True):
    o = {"text": text, "calendar": "lunisolar_joseon", "precision": "day", "reign": reign, "year": y, "month": m, "day": d,
         "leap_month": leap, "day_ganji": ganji, "day_ganji_from": "source_text"}
    if aid:
        o["sillok_article_id"] = aid
    if convert:
        e = kasi(y, m, d, leap)
        o["conversion"] = {"method": "KASI", "service_url": "https://astro.kasi.re.kr/life/lunc", "converted_on": DAY,
                           "gregorian": f"{e['SOLC_YYYY']}-{e['SOLC_MM']}-{e['SOLC_DD']}",
                           "julian": f"{e['JULIAN_YYYY']}-{e['JULIAN_MM']}-{e['JULIAN_DD']}",
                           "ganji_returned": e["LUNC_ILJIN"], "run_id": RUN}
    o["note"] = "day 干支 as printed in the 실록 XML day header (and, for the day's first article, at the head of its text)."
    return {"start": o}


def greg(y, m, d, leap):
    e = kasi(y, m, d, leap)
    return f"{e['SOLC_YYYY']}-{e['SOLC_MM']}-{e['SOLC_DD']}"


def q(when, wo=None, where=None, pol="joseon_kingdom", applies=None):
    x = {"when": when, "polity_status": pol}
    if wo: x["when_original"] = wo
    if where: x["where"] = where
    if applies: x["applies_to"] = applies
    return x


def slog(query, hits):
    return {"corpus": CORPUS, "source_id": S, "query": query, "match_rule": RULE, "hit_count": hits, "run_on": DAY, "run_id": RUN,
            "known_answer_control": CTRL_K, "nonsense_control": CTRL_N}


def cc(term, arts, occ, by):
    return {"term": term, "corpus": CORPUS, "source_id": S, "count_articles": arts, "count_occurrences": occ, "by_reign": by,
            "match_rule": RULE + ". Reign codes: waa 태조, wba 정종, wca 태종, wda 세종, wea 문종, wfa 단종, wga 세조, wha 예종, wia 성종, wja 연산군, wka 중종, wla 인종, wma 명종, wna 선조, wnb 선조수정, woa 광해군(중초), wob 광해군(정초), wpa 인조, wqa 효종, wra 현종, wrb 현종개수, wsa 숙종, wsb 숙종보궐정오, wta 경종, wtb 경종수정, wua 영조, wva 정조, wwa 순조, wxa 헌종, wya 철종",
            "run_on": DAY, "run_id": RUN}


def rec(rid, kind, labels, domains, scope, claims, summary, **kw):
    r = {"schema_version": "2.0.0", "record_id": rid, "kind": kind, "labels": labels, "domains": domains, "scope": scope}
    r.update({k: v for k, v in kw.items() if k in ("same_as",)})
    r["summary"] = summary
    r["claims"] = claims
    for k in ("conflicts", "gaps", "common_misconceptions", "visual_references", "worldbuilding"):
        if k in kw: r[k] = kw[k]
    r["release"] = {"release_doi": None}
    r["review"] = {"status": "draft", "date": DAY, "notes": "P2 demo dossier v0.1 draft. Every claim was drafted by an AI model; none is human-reviewed. Owner review is next (dossier/review_checklist.md)."}
    r["record_provenance"] = {"agent_role": "extraction", "agent_type": "software", "generated_by": GEN, "run_id": RUN, "created_at": NOW}
    return r


def gap(gid, question, why, cands, physical, note=None):
    g = {"gap_id": gid, "question": question, "why_it_matters": why, "candidate_sources": cands, "needs_physical_access": physical, "status": "open"}
    if note: g["note"] = note
    return g


def wb(iid, typ, text, status, based, grade):
    return {"item_id": iid, "type": typ, "text": text, "status": status, "based_on_claims": based, "inherited_grade": grade}


NMK_NOTE = "URL discovered by the pilot-sources run (research/pilot_sources/pilot_sources_url_log_2026-12-04.md); 공공누리 Type 1 reported there [V by that run]. Not re-opened in P2, nothing downloaded."


def nmk(label, obj, relic, depicts, caution=None):
    v = {"label": label, "holder": "국립중앙박물관", "object_number": obj,
         "page_url": f"https://www.museum.go.kr/site/main/relic/search/view?relicId={relic}", "iiif_manifest": None,
         "depicts_claims": depicts, "read_method": "not_read",
         "rights": {"kogl_type": 1, "republish_mode": "link_only", "attribution_text": None, "rights_evidence": "S", "note": NMK_NOTE}}
    if caution: v["caution"] = caution
    return v


OUT = {}

# =====================================================================  1. 화성 성역
c = []
c.append(claim("c001", "definition", "화성 성역(華城城役)은 정조가 수원에 성곽 도시 화성을 쌓은 공사이다. 1796년 10월 22일 정조는 '화성 성역이 3년 만에 이루어졌다'고 말하였다.", "A", "high",
               [sil("wva_12010022_002", "華城城役, 三年告成", "화성 성역이 3년 만에 완성되었다")], qualifiers=q("1794/1796")))
c.append(claim("c002", "terminology", "1793년 1월 12일(양력 1793-02-22) 수원부의 이름을 화성(華城)으로 바꾸고, 부사를 유수로 올려 장용외사와 행궁정리사를 겸하게 했다. 성을 쌓기 1년 전에 고을 이름이 먼저 바뀌었다.", "A", "high",
               [sil("wva_11701012_002", "改號水原府爲華城, 御筆揭額于壯南軒。 陞府使爲留守, 兼壯勇外使、行宮整理使", "수원부의 이름을 화성으로 고치고 … 부사를 유수로 올려 장용외사·행궁정리사를 겸하게 하다")],
               qualifiers=q(greg(1793, 1, 12, False), lunar("정조 17년 1월 12일", "정조 17", 1793, 1, 12, False, "丙午", "wva_11701012_002"))))
c.append(claim("c003", "sub_event", "1794년 1월 15일(양력 1794-02-14) 정조는 팔달산에 올라 성 쌓을 터를 둘러보고, 이 성을 '華城'이라 이름하였다(花와 華가 통한다는 뜻).", "A", "high",
               [sil("wva_11801015_001", "仍登八達山, 周覽築城基址。", "이어 팔달산에 올라 성 쌓을 터를 두루 살폈다"),
                sil("wva_11801015_001", "名此城曰華城, 花與華通。", "이 성을 화성이라 이름하니, 花와 華는 통한다")],
               qualifiers=q(greg(1794, 1, 15, False), lunar("정조 18년 1월 15일", "정조 18", 1794, 1, 15, False, "癸卯", "wva_11801015_001"), where="팔달산(八達山)")))
c.append(claim("c004", "date", "공사 시작일은 자료마다 다르다. 실록위키는 1794년 2월 28일 착공으로 쓰고, 한국민족문화대백과(화성성역의궤 항목)는 1794년 1월부터로 쓴다. 실록에는 착공이나 개기(開基) 기사가 없다.", "B", "medium",
               [web("src-sillokwiki-hwaseong", "1794년(정조 18) 2월 28일부터 착공하여 1796년 9월 10일에 완공한 성이다.", "개설"),
                web("src-encykorea-hwaseong-seongyeok-uigwe", "정조 18년(1794) 1월부터 정조 20년(1796) 8월에 걸친 화성성곽의 축조는", rm="relayed",
                    relayed="research/reviews/reconciliation_history_2026-12-04.md B2/B3")],
               qualifiers=q("1794"), note="The two dates may describe different things (start of all works vs 開基 of the gates; reconciliation B3). Settle from the 의궤 「時日」 (gap g001)."))
c.append(claim("c005", "sub_event", "1796년 8월 18일 화성 공사의 장인과 일꾼들에게 음식을 내려 위로하고 승지를 보내 노고를 물었다.", "A", "high",
               [sil("wva_12008018_001", "○庚寅/犒饋華城役匠手, 遣承旨勞問。", "화성 공역의 장인과 일꾼들을 호궤하고 승지를 보내 위문하다")],
               qualifiers=q("1796", lunar("정조 20년 8월 18일", "정조 20", 1796, 8, 18, False, "庚寅", "wva_12008018_001", convert=False))))
c.append(claim("c006", "sub_event", "1796년 9월 10일(양력 1796-10-10) 화성 성역의 상전(賞典)을 베풀어 총리대신 채제공 등에게 상을 주었다. 실록은 이 날을 '완공'이라 부르지 않는다.", "A", "high",
               [sil("wva_12009010_003", "○施華城城役賞典。 摠理大臣右議政蔡濟恭大虎皮一令", "화성 성역의 상전을 시행하다. 총리대신 우의정 채제공에게 큰 범가죽 1령")],
               qualifiers=q(greg(1796, 9, 10, False), lunar("정조 20년 9월 10일", "정조 20", 1796, 9, 10, False, "壬子", "wva_12009010_003"))))
c.append(claim("c007", "documentation", "1796년 11월 9일(양력 1796-12-07) 『화성성역의궤』 원고가 완성되었고, 정조는 이 책을 간행해 온 세상이 성역의 본말을 알게 하라고 하였다.", "A", "high",
               [sil("wva_12011009_002", "○《華城城役儀軌》成。", "《화성성역의궤》가 이루어지다"),
                sil("wva_12011009_002", "此書刊行, 使擧世人, 曉然知城役本末, 可也。", "이 책을 간행하여 온 세상 사람들이 성역의 본말을 환히 알게 하라")],
               qualifiers=q(greg(1796, 11, 9, False), lunar("정조 20년 11월 9일", "정조 20", 1796, 11, 9, False, "庚戌", "wva_12011009_002"))))
c.append(claim("c008", "cost", "같은 날 정조는 성역에 든 비용이 '거의 80만에 가깝다'고 말했다. 이 문장에는 단위(냥)가 적혀 있지 않다.", "A", "high",
               [sil("wva_12011009_002", "城役所費, 幾近八十萬。", "성역에 든 비용이 거의 80만에 가깝다")],
               value={"type": "quantity", "amount": 800000, "unit": "(unit not written; 냥 by context)"}, qualifiers=q("1796")))
c.append(claim("c009", "cost", "화성성역의궤에 근거한 연구(김균태 2009)에 따르면 예산은 873,517냥(처음 831,705냥 + 추가 41,812냥)이고, 실제 지출(實入)은 약 804,963냥, 부편3의 비용이 약 55,734냥으로 합계 약 860,679냥이다. '87만 냥'은 예산이지 지출이 아니다.", "C", "medium",
               [web("src-kim-2009-hwaseong-materials", "화성성역을 처음 시작할 때 세운 예산은 831,705냥이고 뒤에 추가된 예산은 41,812냥으로서 도합 873,517냥에 이른다.", rm="relayed",
                    relayed="research/reviews/reconciliation_history_2026-12-04.md B8")],
               qualifiers=q("1796"), note="Relayed from the reconciliation's pdftotext read; not re-read in P2, so grade C. The 의궤 財用 table itself is unread (gap g002)."))
c.append(claim("c010", "cost", "정조는 1796년 10월 22일, 화성 성역이 민력을 번거롭게 하지 않고 정규 경비를 쓰지 않았으며, 그 비용 가운데 40만은 금위군 10여 초의 10년 정번(停番)으로 마련한 것이라고 말했다.", "A", "high",
               [sil("wva_12010022_002", "不煩民力, 不費經用者, 雖緣內帑之從前儲蓄, 而其中四十萬, 卽禁衛軍十餘哨之限十年停番之效也。",
                    "민력을 번거롭게 하지 않고 경비를 쓰지 않은 것은 내탕의 저축 덕분이기도 하지만, 그 가운데 40만은 금위군 10여 초를 10년 기한으로 정번한 효과이다")],
               qualifiers=q("1796"), note="This is the king's own account of funding; whether it matches the 의궤 accounts is unchecked."))
OUT["event/cwl-evt-hwaseong-seongyeok"] = rec(
    "cwl-evt-hwaseong-seongyeok", "event",
    {"ko": "화성 성역", "hanja": ["華城城役"], "rr": "hwaseong-seongyeok", "en": "Construction of the Hwaseong fortress (1794–1796)", "alt": ["수원 화성 축성", "화성 축조"]},
    ["architecture", "military", "economy", "events"],
    {"when": "1793/1796", "where": "수원 화성", "polity_status": "joseon_kingdom", "note": "From the 1793 renaming to the 1796 의궤 manuscript. Lunar originals carry the leap flag; Gregorian dates by KASI."},
    c, {"lang": "ko", "text": "1793년 수원부가 화성으로 개명되고(c002), 1794년 정조가 성 터를 보고 성 이름을 붙였다(c003). 착공일은 자료마다 다르다(c004). 1796년 8월 일꾼 위로(c005), 9월 10일 상전(c006), 11월 9일 의궤 원고 완성(c007). 정조는 비용을 '거의 80만'이라 했고(c008), 연구는 예산 873,517냥과 실지출 약 80만~86만 냥을 의궤에서 읽는다(c009).",
        "based_on_claims": ["c002", "c003", "c004", "c005", "c006", "c007", "c008", "c009"]},
    same_as={"other": [{"id": "src-sillokwiki-hwaseong", "url": "https://dh.aks.ac.kr/sillokwiki/index.php/화성(華城)", "match": "close", "read_method": "full_text"}]},
    gaps=[gap("g001", "What day did the works start: 1794-01 (EncyKorea) or 1794-02-28 (실록위키), and is 2월 28일 the 開基 of the gates?", "The two dates are both repeated online; the 실록 records neither.", ["화성성역의궤 권1 「時日」 (print translation, 수원시 1996–97)", "NLK reading room"], True, "Library visit P6."),
          gap("g002", "Do the 화성성역의궤 財用 / 實入 tables give 873,517냥 budget and about 804,963냥 spent, as Kim 2009 reports?", "The cost figures in c009 rest on one paper relayed from a reconciliation note.", ["화성성역의궤 권5·6 財用, 부편3 (print translation)"], True, "Library visit P6."),
          gap("g003", "On what day was the 낙성연 held in 1796-10?", "The day 10월 16일 was seen only in a student report; the 실록 1795–1797 has no 落成 article.", ["화성성역의궤 낙성연도 and its 의주"], True, "Library visit P6.")],
    common_misconceptions=[{"misconception_id": "m001", "popular_claim": "화성은 1796년 9월 10일에 완공되었다.", "where_seen": ["https://dh.aks.ac.kr/sillokwiki/index.php/화성(華城) (read 2026-12-04)"],
                            "verdict": "oversimplified", "why": "The 실록 calls 9월 10일 the 賞典 (awards) and never uses 완공; the builders were feasted on 8월 18일, and EncyKorea ends the works in 8월. '완공일' is a later label for the awards day.", "corrected_by_claims": ["c005", "c006"]},
                           {"misconception_id": "m002", "popular_claim": "화성 축성에 87만 냥이 들었다.", "where_seen": ["This project's own earlier drafts (research/reviews/reconciliation_history_2026-12-04.md B8). Spread outside the project not observed in P2."],
                            "verdict": "oversimplified", "why": "873,517냥 is the budget. Spending was about 804,963냥 (plus about 55,734냥 in 부편3), and the king himself said 'nearly 80만'.", "corrected_by_claims": ["c008", "c009"]}],
    visual_references=[nmk("화성성역의궤 (보물)", "신수20000", 2489, ["c007"], "The printed 의궤 (1801), not the 1796 manuscript.")],
    worldbuilding=[wb("w001", "anachronism_warning", "A scene set at Hwaseong during the 1795 procession should show a city still under construction: the works ran until 1796.", "interpretation", ["c001", "c005", "c006"], "A")])

# =====================================================================  2. 봉수당 진찬
c = []
D13 = lunar("정조 19년 윤2월 13일", "정조 19", 1795, 2, 13, True, "乙未", "wva_11902113_001")
c.append(claim("c001", "date", "1795년 윤2월 13일(양력 1795-04-02) 정조는 화성행궁 봉수당에 나아가 혜경궁에게 진찬을 올렸다.", "A", "high",
               [sil("wva_11902113_001", "○乙未/御奉壽堂, 進饌于惠慶宮。", "봉수당에 나아가 혜경궁에게 진찬하다")],
               qualifiers=q("1795-04-02", D13, ["봉수당(奉壽堂)", "화성행궁"]),
               note="Upgrades cwl-evt-eulmyo-wonhaeng#c010 (relayed, C) to a full-text read (A)."))
c.append(claim("c002", "place", "전날 상침(尙寢)이 행궁 내전 북벽에 남향으로 혜경궁의 자리를 설치했다.", "A", "high",
               [sil("wva_11902113_001", "前一日, 尙寢帥其屬, 設慈宮座於行宮內殿北壁南向", "하루 전 상침이 그 속관을 거느리고 자궁의 자리를 행궁 내전 북벽에 남향으로 설치하다")],
               qualifiers=q("1795-04-02", D13)))
c.append(claim("c003", "participants", "진찬에서 정조가 직접 산호(山呼)를 하여 '千歲, 千歲, 千千歲'를 외쳤고, 명부와 여관 이하가 선 자리에서 함께 소리를 맞추었다.", "A", "high",
               [sil("wva_11902113_001", "唱山呼, 上拱手加額曰千歲, 唱山呼, 曰千歲, 唱再山呼, 曰千千歲。", "산호를 외치면 임금이 두 손을 이마에 얹고 천세라 하고 … 재산호에 천천세라 하다"),
                sil("wva_11902113_001", "凡呼千歲, 命婦及女官以下, 皆於立位齊聲應之。", "천세를 부를 때마다 명부와 여관 이하가 선 자리에서 일제히 소리 내어 응하다")],
               qualifiers=q("1795-04-02", D13), note="Directly relevant to the 千歲/萬歲 explainer (cwl-con-cheonse-manse)."))
c.append(claim("c004", "relation", "이 진찬은 을묘원행의 일정으로 미리 계획되었다. 윤2월 1일 하교는 9일에 자궁을 모시고 현륭원에 참배하고 화성행궁에 이르러 진찬하고 양로연을 행한다고 했다.", "A", "high",
               [sil("wva_11902101_002", "初九日陪慈宮, 詣顯隆園展謁, 至華城行宮, 進饌于慈宮, 仍行養老宴。", "9일에 자궁을 모시고 현륭원에 나아가 참배하고, 화성행궁에 이르러 자궁에게 진찬하고 이어 양로연을 행한다")],
               value={"type": "record_ref", "record_ref": "cwl-evt-eulmyo-wonhaeng"}, qualifiers=q("1795")))
c.append(claim("c005", "sub_event", "같은 해 혜경궁에게는 두 번째 진찬이 있었다. 6월 18일(양력 1795-08-02) 정조는 명정전에서 치사·전문·표리를 올리고 내전에서 진찬하였다. 그러므로 1795년의 '회갑연'은 하나가 아니다.", "A", "high",
               [sil("wva_11906018_001", "○丁酉/御明政殿, 親傳致詞、箋文、表裏, 詣內殿, 行親上禮, 進饌于慈宮。", "명정전에 나아가 친히 치사·전문·표리를 전하고, 내전에 나아가 친상례를 행하고 자궁에게 진찬하다")],
               qualifiers=q("1795-08-02", lunar("정조 19년 6월 18일", "정조 19", 1795, 6, 18, False, "丁酉", "wva_11906018_001"), "창경궁 내전")))
c.append(claim("c006", "outcome", "봉수당 진찬에 쓴 술잔 兕觥은 1800년 1월 왕세자 관례의 예작(醴爵)에 다시 쓰도록 명해졌다.", "A", "high",
               [sil("wva_12401013_005", "○命冠禮時醴爵, 以乙卯奉壽堂進饌時兕觥入用", "관례 때의 예작은 을묘년 봉수당 진찬 때의 시굉을 쓰라고 명하다")],
               qualifiers=q("1800")))
OUT["event/cwl-evt-bongsudang-jinchan"] = rec(
    "cwl-evt-bongsudang-jinchan", "event",
    {"ko": "봉수당 진찬", "hanja": ["奉壽堂進饌"], "rr": "bongsudang-jinchan", "en": "Banquet for Lady Hyegyeong at Bongsudang, Hwaseong (1795)", "alt": ["혜경궁 회갑 진찬(화성)"]},
    ["events", "ritual", "customs"],
    {"when": "1795", "where": "화성행궁 봉수당", "polity_status": "joseon_kingdom"},
    c, {"lang": "ko", "text": "1795년 윤2월 13일(양력 4월 2일) 화성행궁 봉수당에서 정조가 혜경궁에게 올린 진찬(c001). 원행 일정으로 미리 계획되었고(c004), 정조가 직접 '千歲'를 외쳤다(c003). 같은 해 6월 18일 창경궁에서 두 번째 진찬이 있었다(c005).",
        "based_on_claims": ["c001", "c003", "c004", "c005"]},
    conflicts=[],
    gaps=[gap("g001", "What did the 원행을묘정리의궤 record for this banquet: the 찬품 (dishes), the 樂章, the 儀註 and the list of guests?", "The 실록 gives the rite only; a creator needs the table, music and seating, which are in the 의궤 권4 and its 도식.", ["원행을묘정리의궤 권4 진찬 (print translation)", "NLK reading room"], True, "Library visit P6."),
          gap("g002", "Which 1795 진찬 does EncyKorea call the formal 회갑연 at 연희당, and where does the name 연희당 come from?", "c005's 실록 article says only 內殿.", ["원행을묘정리의궤 부편"], True, "Library visit P6.")],
    common_misconceptions=[{"misconception_id": "m001", "popular_claim": "혜경궁의 회갑연은 1795년 화성에서 한 번 열렸다.", "where_seen": ["This project's own earlier drafts (research/reviews/reconciliation_history_2026-12-04.md B6). Spread outside the project not observed in P2."],
                            "verdict": "oversimplified", "why": "The 실록 records two 진찬 for her in 1795: 윤2월 13일 at 봉수당 and 6월 18일 in the palace.", "corrected_by_claims": ["c001", "c005"]}],
    visual_references=[nmk("화성능행도 병풍 (8폭; 봉수당진찬도 포함)", "덕수1042", 4508, ["c001"], "Painted after the event; a depiction, not a record. Panel identification not re-checked in P2."),
                       nmk("화성원행의궤도 (화첩)", "신수201", 1919, ["c001"], "Album of the 의궤 illustrations; panel list not read in P2.")],
    worldbuilding=[wb("w001", "visual_brief", "At the banquet the king himself leads the 'thousand years' acclamation for his mother, and the court ladies answer in unison from where they stand.", "interpretation", ["c003"], "A")])

# =====================================================================  3. 양로연
c = []
D14 = lunar("정조 19년 윤2월 14일", "정조 19", 1795, 2, 14, True, "丙申", "wva_11902114_002")
A = "wva_11902114_002"
c.append(claim("c001", "date", "1795년 윤2월 14일(양력 1795-04-03) 정조는 화성행궁 낙남헌에서 양로연을 베풀었다. 봉수당 진찬 다음 날이다.", "A", "high",
               [sil(A, "○御洛南軒, 行養老宴。", "낙남헌에 나아가 양로연을 행하다")], qualifiers=q("1795-04-03", D14, ["낙남헌(洛南軒)", "화성행궁"])))
c.append(claim("c002", "participants", "참석한 노인은 왕을 수행한 노인 영의정 홍낙성 등 15명과 사서인(士庶) 노인 374명이었다.", "A", "high",
               [sil(A, "隨駕老人領議政洪樂性等十五人、士庶老人三百七十四人以次入庭。", "수가 노인 영의정 홍낙성 등 15인과 사서 노인 374인이 차례로 뜰에 들어오다")],
               value={"type": "quantity", "amount": 389, "unit": "persons (15 + 374)"}, qualifiers=q("1795-04-03", D14)))
c.append(claim("c003", "sub_event", "정조는 '내가 노인들을 위해 일어서겠다'며 자리 앞에 의자를 놓고 일어섰다.", "A", "high",
               [sil(A, "上曰: \"予當爲群老興。\" 設座榻於幄次之前, 以示尊年之意。", "임금이 '내가 마땅히 노인들을 위해 일어나겠다' 하고, 장막 앞에 좌탑을 설치하여 나이를 높이는 뜻을 보이다")],
               qualifiers=q("1795-04-03", D14)))
c.append(claim("c004", "sub_event", "노인들에게 노란 명주 수건을 나누어 주어 지팡이 머리에 매게 하고, 각각 비단 한 단을 내렸다.", "A", "high",
               [sil(A, "分頒黃紬巾, 使群老繫杖頭, 各賜帛一段。", "황주건을 나누어 주어 노인들이 지팡이 머리에 매게 하고, 각각 비단 1단을 내리다")], qualifiers=q("1795-04-03", D14)))
c.append(claim("c005", "purpose", "정조는 이 잔치를 혜경궁의 은혜로 돌렸다: '노인들이 취하고 배부른 것도 우리 자궁께서 내리신 것이다.'", "A", "high",
               [sil(A, "群老醉飽, 亦我慈宮之賜也。", "노인들이 취하고 배부른 것 또한 우리 자궁께서 내리신 것이다")], qualifiers=q("1795-04-03", D14)))
c.append(claim("c006", "sub_event", "음식을 내리자 노인들이 모두 일어나 춤추며 '千歲'를 외쳤다.", "A", "high",
               [sil(A, "賜饌, 群老皆起舞, 呼千歲。", "음식을 내리니 노인들이 모두 일어나 춤추며 천세를 부르다")], qualifiers=q("1795-04-03", D14)))
c.append(claim("c007", "sub_event", "의식 음악으로 《여민락령》과 《낙양춘곡》이 연주되었다.", "A", "high",
               [sil(A, "樂作《與民樂令》", "《여민락령》을 연주하다"), sil(A, "樂作《洛陽春曲》", "《낙양춘곡》을 연주하다")], qualifiers=q("1795-04-03", D14)))
OUT["event/cwl-evt-nangnamheon-yangnoyeon"] = rec(
    "cwl-evt-nangnamheon-yangnoyeon", "event",
    {"ko": "낙남헌 양로연", "hanja": ["洛南軒養老宴"], "rr": "nangnamheon-yangnoyeon", "en": "Banquet for the elderly at Nangnamheon, Hwaseong (1795)"},
    ["events", "ritual", "customs", "social_structure"],
    {"when": "1795", "where": "화성행궁 낙남헌", "polity_status": "joseon_kingdom"},
    c, {"lang": "ko", "text": "1795년 윤2월 14일(양력 4월 3일) 낙남헌 양로연(c001). 노인 389명(c002)에게 노란 수건과 비단을 주고(c004), 왕이 노인을 위해 일어섰으며(c003), 노인들은 춤추며 천세를 외쳤다(c006). 왕은 이를 혜경궁의 은혜로 돌렸다(c005).",
        "based_on_claims": ["c001", "c002", "c003", "c004", "c005", "c006"]},
    gaps=[gap("g001", "Does the 원행을묘정리의궤 give the same number of elders (15 + 374) and the names, ages and gifts?", "The 실록 count is the only one read; the 의궤 lists may differ.", ["원행을묘정리의궤 권4 양로연 (print translation)"], True, "Library visit P6.")],
    visual_references=[nmk("화성능행도 병풍 (낙남헌양로연도 포함)", "덕수1042", 4508, ["c001"], "Panel identification not re-checked in P2.")],
    worldbuilding=[wb("w001", "visual_brief", "Old men and commoners with yellow silk cloths tied to the tops of their walking staffs, a gift from the king.", "interpretation", ["c004"], "A")])

# =====================================================================  4. 거중기
c = []
GE = "src-encykorea-geojunggi"
c.append(claim("c001", "definition", "거중기는 역학적 원리로 무거운 물체를 들어 올리는 데 쓰던 기구이다.", "B", "high",
               [web(GE, "역학적인 원리를 이용하여 무거운 물체를 들어올리는 데 사용하던 기구.", "정의")], qualifiers=q("1792/1796")))
c.append(claim("c002", "relation", "거중기는 정조 때 수원성곽을 쌓는 데 쓰였고, 정약용의 『기중도설(起重圖說)』에 그림과 함께 설명되어 있다. 도르래로 물체를 들어 올리는 구조이다.", "B", "medium",
               [web(GE, "조선시대 정조 때에 수원성곽을 쌓는 데 사용되었으며, 정약용(丁若鏞)의 ≪기중도설 起重圖說≫에는 그림과 함께 설명되어 있는데 도르래를 이용하여 물체를 들어올리게끔 되어 있다.", "내용")],
               qualifiers=q("1794/1796"), note="Medium because the 의궤 figures (起重全圖/分圖) and its usage record were not read (gap g001)."))
c.append(claim("c003", "historiography", "백과사전은 거중기가 테렌츠(鄧玉函)의 『기기도설』과 왕징의 『제기도설』의 영향을 받아 만들어진 것으로 '생각된다'고 쓴다. 영향 관계는 추정으로 표시되어 있다.", "B", "medium",
               [web(GE, "≪기기도설 奇器圖說≫과 명나라의 왕징(王徵)이 저술한 ≪제기도설 諸器圖說≫에 영향을 받아 제작된 것으로 생각된다.", "내용")],
               status="interpretation", reasoning="The encyclopedia itself hedges ('생각된다'); the record keeps the hedge rather than stating influence as fact.", qualifiers=q("1792/1796")))
c.append(claim("c004", "terminology", "조선왕조실록(태조–철종)에는 擧重機·起重架·擧重架·起重機라는 말이 한 번도 나오지 않는다. 실록만으로는 거중기의 이름도 사용도 확인할 수 없다.", "D", "medium", [],
               reasoning="A measured absence: four name forms, 0 articles each, with a known-answer control (華城, 225 articles) and a nonsense control (XQZJ, 0). The schema cannot grade an absence above D because grade C+ needs a supporting citation.",
               attestation={"status": "not_attested_in_searched_corpus", "search_log": [slog("擧重機", 0), slog("起重架", 0), slog("擧重架", 0), slog("起重機", 0)]},
               corpus_counts=[cc("擧重機", 0, 0, {}), cc("起重架", 0, 0, {})], qualifiers=q("1392/1863")))
OUT["concept/cwl-con-geojunggi"] = rec(
    "cwl-con-geojunggi", "concept",
    {"ko": "거중기", "hanja": ["擧重機", "起重架"], "rr": "geojunggi", "en": "Geojunggi (pulley crane used at Hwaseong)"},
    ["technology", "architecture"],
    {"when": "1792/1796", "where": "수원 화성", "polity_status": "joseon_kingdom", "note": "起重架 is the name in 정약용's 「起重圖說」 per EncyKorea; which form the 의궤 uses is unread (g001)."},
    c, {"lang": "ko", "text": "도르래로 무거운 물체를 드는 기구로, 화성 축성에 쓰였고 정약용의 『기중도설』에 그림이 있다(c001, c002). 서양 기계서의 영향은 추정이다(c003). 실록에는 이름이 나오지 않는다(c004).",
        "based_on_claims": ["c001", "c002", "c003", "c004"]},
    same_as={"encykorea": {"id": "E0001891", "url": "https://encykorea.aks.ac.kr/Article/E0001891", "match": "exact", "read_method": "full_text"}},
    gaps=[gap("g001", "What does the 화성성역의궤 권수 show and say about the crane (起重全圖, 起重分圖), which name does it use, and does it record how many were made and used?", "Every statement about use at Hwaseong rests on the encyclopedia; the 실록 is silent (c004).", ["화성성역의궤 권수 도설 (print translation)", "NMK 신수20000 images"], True, "Library visit P6."),
          gap("g002", "Is the often-repeated saving of 4만 냥 from the crane attested, and where (정약용 「自撰墓誌銘」)?", "A cost claim without a located source should not be repeated.", ["여유당전서 (ITKC is robots-disallowed: owner decision C4)", "print 여유당전서"], True, "Not stated as fact anywhere in this record.")],
    visual_references=[nmk("화성성역의궤 (보물)", "신수20000", 2489, ["c002"], "The 의궤 contains crane diagrams per secondary sources; not checked in P2.")])

# =====================================================================  5. 장용영 (upgrade of the example)
ex = json.loads((ROOT / "schema/examples/cwl-grp-jangyongyeong.json").read_text(encoding="utf-8"))
r = copy.deepcopy(ex)
new = []
new.append(claim("c011", "founding", "실록의 1793년 장용청 연혁 기사에 따르면 1782년(壬寅)에 무예출신 등 30명을 뽑아 명정전 남랑에 번을 서게 했고, 1785년(乙巳) 장용위(壯勇衛)라 부르고 20명을 늘렸으니, 이것이 장용영의 시작이다.", "A", "high",
                 [sil("wva_11701012_003", "乙巳, 號壯勇衛, 仍增二十人, 此壯勇營設施之權輿也。", "을사년에 장용위라 부르고 20명을 늘렸으니, 이것이 장용영 설치의 시초이다")],
                 qualifiers=q("1782/1785"), note="Upgrades c002 (C) with the 실록's own chronology."))
new.append(claim("c012", "structure", "1793년 1월 12일(양력 1793-02-22) 수원부를 화성으로 고치고 유수가 장용외사(壯勇外使)를 겸하게 했다. 같은 날 장용영 병방을 장용사(壯勇使)로 고치고 도제거를 두었다. 이것이 외영(화성)과 내영(한성) 체제의 시작이다.", "A", "high",
                 [sil("wva_11701012_002", "陞府使爲留守, 兼壯勇外使、行宮整理使", "부사를 유수로 올려 장용외사·행궁정리사를 겸하게 하다"),
                  sil("wva_11701012_002", "改壯勇營兵房爲壯勇使, 置都提擧", "장용영 병방을 장용사로 고치고 도제거를 두다")],
                 qualifiers=q(greg(1793, 1, 12, False), lunar("정조 17년 1월 12일", "정조 17", 1793, 1, 12, False, "丙午", "wva_11701012_002")),
                 note="Upgrades c004/c005 (C)."))
new.append(claim("c013", "strength", "1793년 1월 25일 장용영이 올린 내외영 절목은 외영의 참조 군병을 별효사 2초, 마병 4초, 속오 26초, 각색 표하 547명, 치중군 200명으로 정했다.", "A", "high",
                 [sil("wva_11701025_003", "參操軍兵, 則別驍士二哨, 馬兵四哨, 束伍二十六哨, 各色標下五百四十七名, 輜重軍二百名。", "참조 군병은 별효사 2초, 마병 4초, 속오 26초, 각색 표하 547명, 치중군 200명")],
                 qualifiers=q("1793"), note="An establishment on paper (節目), not a head count. The 1793-08-29 and 10-21 절목 revise it."))
new.append(claim("c014", "purpose", "1798년 비변사의 외영 5읍 군병 절목은 화성에 외영을 둔 목적을 '선침(현륭원)을 받들어 지키기 위함'이라고 적었다.", "A", "high",
                 [sil("wva_12210019_005", "華城之設外營, 爲拱護仙寢也", "화성에 외영을 설치한 것은 선침을 받들어 호위하기 위함이다")], qualifiers=q("1798"),
                 note="The court's stated purpose. c010 (C) gives a historians' reading (weakening the 5군영); both can be true, and they are kept apart."))
new.append(claim("c015", "abolition", "1802년 1월 20일(순조 2) 장용영을 혁파하라는 명이 내려졌고, 영의정 심환지가 그 계를 올렸다.", "A", "high",
                 [sil("wwa_10201020_002", "○命罷壯勇營。 領議政沈煥之啓言", "장용영을 혁파하라고 명하다. 영의정 심환지가 아뢰기를")],
                 qualifiers=q("1802"), note="Upgrades c008 (C)."))
r["claims"] += new
r["labels"]["alt"] = sorted(set(r["labels"].get("alt", []) + ["장용영 외영", "壯勇外營"]))
r["summary"] = {"lang": "ko", "text": "정조의 친위 군영. 실록 연혁 기사로는 1782년 30명의 번에서 시작해 1785년 장용위가 되었다(c011). 1793년 수원부가 화성이 되며 유수가 장용외사를 겸해 외영이 서고 병방이 장용사가 되었다(c012, c013). 조정은 외영의 목적을 현륭원 호위라 했다(c014). 1802년 혁파(c015).",
                "based_on_claims": ["c011", "c012", "c013", "c014", "c015"]}
r["gaps"] = r.get("gaps", []) + [gap("g002", "How did the 장용영 외영 serve in the 1795 procession (escort order, 城操 on 윤2-12, the 夜操)?", "The 실록 has the program (wva_11902009_003) but not the order of march; that is in the 원행을묘정리의궤 반차도 and 권3.", ["원행을묘정리의궤 반차도 (print translation)"], True, "Library visit P6.")]
r["review"] = {"status": "draft", "date": DAY, "notes": "Upgraded in P2 from schema/examples/cwl-grp-jangyongyeong.json (left unchanged). c001–c010 are the ported claims (grade C, model summaries); c011–c015 add full-text 실록 reads at grade A. Owner review next."}
r["record_provenance"] = dict(r["record_provenance"], ported_from="schema/examples/cwl-grp-jangyongyeong.json (P2 upgrade, run 20261204-p2-dossier)")
OUT["group/cwl-grp-jangyongyeong"] = r

# =====================================================================  6. 冕旒冠
c = []
EM = "src-encykorea-myeollyugwan"; SWM = "src-sillokwiki-myeollyugwan"
c.append(claim("c001", "physical.form", "조선 국왕의 면류관은 9류(앞뒤 18류)였다. 한국민족문화대백과는 『국조오례의서례』를 인용해 이렇게 쓴다.", "B", "high",
               [web(EM, "면류(冕旒)는 9류로서 앞뒤 18류인데 유마다 주(朱)·백·창(蒼)·황·흑의 5채옥을 차례로 꿰었다.", "내용")], qualifiers=q("1392/1897", pol="joseon_kingdom")))
c.append(claim("c002", "legal_basis", "9류 면복은 명의 사여 제도에서 왔다. 1403년 명 예부 자문은 국왕 관복으로 '九旒平天冠' 한 정을 보낸다고 적었다.", "A", "high",
               [sil("wca_10310027_001", "國王冠服一副、香皂皺紗九旒平天冠一頂", "국왕 관복 1벌, 향조추사 구류평천관 1정")],
               qualifiers=q("1403"),
               corpus_counts=[cc("九旒", 15, 18, {"wca": 1, "wda": 5, "wea": 1, "wfa": 2, "wha": 1, "wia": 2, "wta": 1, "wwa": 2}),
                              cc("十二旒", 0, 0, {})]))
c.append(claim("c003", "applicability.period", "9류는 조선 후기까지 이어졌다. 1720년 경종의 즉위 의식에서 사왕(嗣王)은 '平天九旒冠'을 썼다.", "A", "high",
               [sil("wta_10006013_004", "嗣王戴平天九旒冠, 御黑冕服", "사왕이 평천 구류관을 쓰고 흑면복을 입다")], qualifiers=q("1720")))
c.append(claim("c004", "change_event", "1897년 고종이 황제로 즉위하면서 면류관도 천자의 12류면으로 바뀌었다.", "B", "high",
               [web(EM, "1897년 고종이 황제로 즉위하면서, 면류관도 천자의 면류관인 12류면으로 바뀌었다.", "내용")],
               qualifiers=q("1897", pol="korean_empire")))
c.append(claim("c005", "variation", "대한제국의 『대한예전』(1898)에서는 황제가 12류, 황태자가 9류 면류관을 썼다. 왕국 시기의 왕세자는 8류였다.", "B", "high",
               [web(SWM, "황제는 12류 7채 12옥의 십이류면을 사용하고 황태자는 9류 5채 9옥의 구류면을 사용하였다.", "개설"),
                web(EM, "또 세자의 8류관은, “9류면과 모든 양식이 같으나", "내용")],
               qualifiers=q("1898", pol="korean_empire")))
c.append(claim("c006", "terminology", "실록(태조–철종)에는 '十二旒'가 한 번도 나오지 않는다. '九旒'는 15개 기사에 나온다. 12류는 대한제국 이후의 일이며, 고종·순종실록은 이 검색에 포함되지 않았다.", "D", "medium", [],
               reasoning="Measured absence with controls (華城 225 articles; XQZJ 0). The 고종·순종실록 (1897 onward) are a separate dataset and were not searched, so this says nothing about the empire period.",
               attestation={"status": "not_attested_in_searched_corpus", "search_log": [slog("十二旒", 0)]}, qualifiers=q("1392/1863")))
c.append(claim("c007", "historiography", "실록위키는 끈 색에 관한 문헌 충돌을 짚는다: 『국조오례서례』에는 자색 끈(紫組)이 있으나 『태종실록』과 『상방정례』에는 보이지 않는다.", "B", "medium",
               [web(SWM, "『국조오례서례』에는 자색 끈[紫組] 두 줄을 늘여서 턱 아래에서 묶는다는 내용이 보이지만, 『태종실록』이나 『상방정례』 등의 기록에 자색 끈은 보이지 않는다.", "형태")],
               qualifiers=q("1392/1897")))
c.append(claim("c008", "existence_of_example", "현재 남아 있는 면류관 유물은 없다. 순종이 황제용 면복을 입은 사진에서 12류면을 확인할 수 있다.", "B", "medium",
               [web(SWM, "현재 면류관 유물은 남아 있지 않으나, 순종의 황제용 면복을 입은 사진에서 12류면을 사용하고 있는 모습을 확인할 수 있으며", "형태")],
               qualifiers=q("1907/1910", pol="korean_empire")))
OUT["concept/cwl-con-myeollyugwan"] = rec(
    "cwl-con-myeollyugwan", "concept",
    {"ko": "면류관", "hanja": ["冕旒冠"], "rr": "myeollyugwan", "en": "Mianliu crown: 9 strands for a Joseon king, 12 for the Korean Empire", "alt": ["평천관(平天冠)", "구류면", "십이류면"]},
    ["clothing", "ritual", "government"],
    {"when": "1392/1910", "polity_status": "any",
     "note": "Controversy explainer. Answers kocca_gap failure test row 1 (21세기 대군부인, 2026: the crown case, type IGNORED). Polity matters: 9류 under the kingdom (joseon_kingdom), 12류 from the 1897 empire (korean_empire)."},
    c, {"lang": "ko", "text": "조선 국왕은 명의 사여 제도에 따른 9류 면류관을 썼고(c001, c002) 이는 1720년에도 확인된다(c003). 1897년 대한제국 선포로 황제는 12류, 황태자는 9류가 되었다(c004, c005). 실록(태조–철종)에 十二旒는 없다(c006).",
        "based_on_claims": ["c001", "c002", "c003", "c004", "c005", "c006"]},
    same_as={"encykorea": {"id": "E0018145", "url": "https://encykorea.aks.ac.kr/Article/E0018145", "match": "exact", "read_method": "full_text"}},
    conflicts=[{"conflict_id": "x001", "claim_ids": ["c001", "c004"], "nature": "polity", "description": "9류 and 12류 are both 'the Korean king's crown' depending on period.", "resolution": "reconciled",
                "resolution_note": "Not a contradiction: 9류 applies to the kingdom (to 1897-10), 12류 to the emperor of the 대한제국. Each claim carries its polity_status.", "independent_sources": False}],
    gaps=[gap("g001", "Do the 고종실록 / 순종실록 record the 12류 crown at the 1897 enthronement?", "c004 rests on EncyKorea only; the primary record for 1897 was not searched (separate dataset 15053646).", ["data.go.kr 15053646 (고종·순종실록 bulk)", "대한예전 (1898)"], False, "Not a library item: download the second dataset.")],
    common_misconceptions=[{"misconception_id": "m001", "popular_claim": "Korean kings wore the 9-strand crown, so a Korean monarch on screen should wear 9류.", "where_seen": ["21세기 대군부인 (2026) controversy: production apology, https://v.daum.net/v/20260516185538912 (via research/kocca_gap/kocca_gap_failure_test_2026-12-04.md row 1)"],
                            "verdict": "polity_shifted", "why": "9류 is right for the kingdom; from 1897 the emperor wore 12류. A modern setting that descends from the 대한제국 inherits the imperial form.", "corrected_by_claims": ["c001", "c004"]}],
    worldbuilding=[wb("w001", "setting_transfer_note", "An alternate-history 21st-century Korean monarchy that continues the 대한제국 would inherit the emperor's 12류 crown; only one that never became an empire would keep 9류. Writers should decide which line their setting continues before choosing the crown.", "interpretation", ["c001", "c004"], "B")])

# =====================================================================  7. 千歲 / 萬歲
c = []
c.append(claim("c001", "practice", "조선 조정 자체의 하례 의식에서 신하들은 '千歲, 千歲, 千千歲'를 외쳤다. 1418년 상왕 봉숭 의식의 의주가 그 예이다.", "A", "high",
               [sil("wda_10011007_009", "山呼千歲, 山呼千歲, 再山呼千千歲。", "산호 천세, 산호 천세, 재산호 천천세")], qualifiers=q("1418"),
               corpus_counts=[cc("呼千歲", 38, 52, {"waa": 2, "wca": 2, "wda": 6, "wga": 1, "wia": 1, "wua": 18, "wva": 6, "wwa": 2}),
                              cc("千千歲", 36, 49, {"wda": 13, "wfa": 1, "wga": 5, "wia": 5, "wma": 1, "wsa": 1, "wua": 2, "wva": 3, "wwa": 5})]))
c.append(claim("c002", "practice", "황제의 조서를 맞는 의식에서는 같은 산호가 '萬歲, 萬歲, 萬萬歲'였다(1428년 예조의 영조서 의주).", "A", "high",
               [sil("wda_11003019_002", "山呼萬歲, 山呼萬歲, 再山呼萬萬歲", "산호 만세, 산호 만세, 재산호 만만세")], qualifiers=q("1428"),
               corpus_counts=[cc("呼萬歲", 21, 25, {"waa": 1, "wda": 4, "wfa": 1, "wga": 4, "wia": 5, "wka": 1, "wna": 1, "woa": 1, "wpa": 1, "wua": 1, "wva": 1})]))
c.append(claim("c003", "practice", "1397년 성절(명 황제의 생일)에 신하들이 태조에게 千歲를 부르자, 태조는 '오늘은 황제의 수를 비는 날인데 과인에게 천세를 부르는 것이 옳은가' 하고 앞으로는 그치게 하였다.", "A", "high",
               [sil("waa_10609022_001", "群臣呼千歲, 上曰: \"今日爲皇帝祝壽耳。 乃爲寡人呼千歲可乎? 心實未安, 自今止之。\"", "신하들이 천세를 부르니, 임금이 '오늘은 황제를 위해 축수할 뿐이다. 과인을 위해 천세를 부르는 것이 옳은가? 마음이 실로 편치 않으니 이제부터 그치라' 하다")],
               qualifiers=q("1397")))
c.append(claim("c004", "practice", "18세기에도 왕에게 부르는 산호는 千歲였다. 1795년 봉수당 진찬에서 정조는 혜경궁에게 千歲를 불렀고, 다음 날 양로연에서 노인들이 千歲를 불렀다.", "A", "high",
               [sil("wva_11902113_001", "唱山呼, 上拱手加額曰千歲", "산호를 외치니 임금이 두 손을 이마에 얹고 천세라 하다"),
                sil("wva_11902114_002", "群老皆起舞, 呼千歲。", "노인들이 모두 일어나 춤추며 천세를 부르다")], qualifiers=q("1795")))
c.append(claim("c005", "variation", "예외: 1392년 7월 17일 태조 즉위일에 백관이 늘어서 절하고 북을 치며 '萬歲'를 불렀다.", "A", "high",
               [sil("waa_10107017_001", "百官羅拜, 擊皷呼萬歲, 太祖甚恐", "백관이 늘어서 절하고 북을 치며 만세를 부르니 태조가 매우 두려워하다")], qualifiers=q("1392"),
               counter_examples=[{"source_id": S, "locator": "waa_10107017_001", "when": "1392", "quote_original": "擊皷呼萬歲", "read_method": "full_text", "note": "Coup-day accession of 태조, before Ming investiture and before any Joseon rite was written."}]))
c.append(claim("c006", "variation", "예외: 1506년 9월 2일 중종반정 즉위 교서 반포 뒤 조정 신하들이 모두 '萬歲'를 불렀다.", "A", "high",
               [sil("wka_10109002_001", "庭臣咸呼萬歲, 歡聲雷騰。", "뜰의 신하들이 모두 만세를 부르니 환호성이 우레 같았다")], qualifiers=q("1506"),
               counter_examples=[{"source_id": S, "locator": "wka_10109002_001", "when": "1506", "quote_original": "庭臣咸呼萬歲", "read_method": "full_text", "note": "Second coup-day accession (중종반정)."}]))
c.append(claim("c007", "variation", "실록의 呼萬歲 21개 기사를 읽어 분류하면, 황제·명청 관련 의식과 사건 6건, 중국 고사·전례 인용 4건, 왕에게 바친 가요·시부(詩賦) 9건, 반정 즉위일 2건이다. 따라서 '萬歲는 황제에게만'이라는 규칙은 의례의 산호에는 대체로 맞지만, 문학적 표현에서는 조선 왕에게도 萬歲가 쓰였다.", "A", "medium",
               [sil("wga_10611004_001", "無小無大, 士女雲靄, 爭呼萬歲。", "작은 이 큰 이 없이 사녀들이 구름처럼 모여 다투어 만세를 부르다"),
                sil("wia_10701010_001", "山呼萬歲獻瑤觴", "산호 만세하며 옥잔을 올리다")],
               status="interpretation",
               reasoning="Classification of all 21 呼萬歲 articles by this run (contexts listed in the P2 work log): imperial rites or Ming/Qing events 6 (1428, 1450, 1455, 1596, 1622, 1644); Chinese anecdotes or precedents 4 (1475, 1476, 1774, 1792); songs and odes to Joseon kings 9 (1429, 1433, 1458, 1460, 1464, 1465, 1476, 1487, 1488); coup accessions 2 (1392, 1506). The 1429 ode is in a 事大 context and could be classed with the first group.",
               qualifiers=q("1392/1863")))
c.append(claim("c008", "historiography", "1774년 영조가 '전상(殿上)에서 어찌 호숭(呼嵩)하는 일이 있는가' 묻자 대신들은 옛날에는 전상에서 모두 萬歲를 불렀다고 답했다. 18세기 신하들도 萬歲를 중국 고사로 인식하고 있었다.", "A", "medium",
               [sil("wua_15001002_002", "上曰: \"殿上豈有呼嵩之事?\" 大臣以古有殿上, 皆呼萬歲仰對。", "임금이 '전상에서 어찌 호숭하는 일이 있는가' 하니, 대신들이 옛날에는 전상에서 모두 만세를 불렀다고 우러러 대답하다")],
               status="interpretation", reasoning="The ministers answer with an ancient precedent (古) while themselves shouting 千歲 in the same article; reading this as '萬歲 was understood as ancient/Chinese usage' is an inference.",
               qualifiers=q("1774")))
OUT["concept/cwl-con-cheonse-manse"] = rec(
    "cwl-con-cheonse-manse", "concept",
    {"ko": "천세와 만세 (산호)", "hanja": ["千歲", "萬歲", "山呼"], "rr": "cheonse-manse", "en": "Cheonse vs manse: the acclamation for the Joseon king", "alt": ["산호(山呼)", "호숭(呼嵩)"]},
    ["ritual", "language", "government"],
    {"when": "1392/1863", "polity_status": "joseon_kingdom",
     "note": "Controversy explainer. Answers kocca_gap failure test row 2 (21세기 대군부인, 2026: 千歲 or 萬歲; type UNFINDABLE). Corrected per adversarial review C7: the 실록 largely bears out the 千歲 rule, with exceptions at coup-day accessions (1392, 1506). The empire period (1897–) is not covered by the searched corpus."},
    c, {"lang": "ko", "text": "조선 조정의 의례에서 왕에게 부르는 산호는 千歲·千千歲였고(c001, c004), 황제 관련 의례는 萬歲였다(c002). 태조는 1397년 황제 생일에 자신에게 천세를 부르지 못하게 했다(c003). 예외는 1392·1506년 반정 즉위일(c005, c006)과 왕에게 바친 가요·시부(c007)다.",
        "based_on_claims": ["c001", "c002", "c003", "c004", "c005", "c006", "c007"]},
    conflicts=[{"conflict_id": "x001", "claim_ids": ["c001", "c005", "c006"], "nature": "scope", "description": "The rite says 千歲 for the king, but courtiers shouted 萬歲 at two accessions.", "resolution": "reconciled",
                "resolution_note": "Both coup-day accessions happened outside the written rite (1392 before any Joseon rite; 1506 at a coup). They are exceptions, not evidence that 萬歲 was the norm.", "independent_sources": False}],
    gaps=[gap("g001", "When did 萬歲 become the acclamation for the Korean ruler: at the 1897 enthronement as emperor?", "The searched corpus ends with 철종; the 1897 change is [S] only in the project.", ["고종실록 (data.go.kr 15053646)", "대한예전 (1898)"], False, "Not a library item.")],
    common_misconceptions=[{"misconception_id": "m001", "popular_claim": "조선 왕에게는 천세만 불렀고 만세는 황제에게만 썼다.", "where_seen": ["https://www.dt.co.kr/article/11657626 ('제후(왕)이나 황태자는 '천세'(千歲)를 썼다'), via research/kocca_gap/kocca_gap_failure_test_2026-12-04.md row 2"],
                            "verdict": "oversimplified", "why": "True for the ceremonial acclamation, but the 실록 records 萬歲 for 태조 (1392) and 중종 (1506) and in nine songs and odes to Joseon kings.", "corrected_by_claims": ["c001", "c005", "c006", "c007"]}],
    worldbuilding=[wb("w001", "setting_transfer_note", "A setting that continues the 대한제국 (1897–) would plausibly use 萬歲 for its monarch; one that continues the kingdom would use 千歲 in court ceremony. Crowds and songs might use 萬歲 either way.", "interpretation", ["c001", "c002", "c007"], "A")])

# =====================================================================  8. 薨 / 昇遐
c = []
c.append(claim("c001", "practice", "세종(1450)부터 선조(1608)까지 재위 중 죽은 왕의 사망 기사는 '上薨'으로 적혔다. 세종·문종·예종·성종·중종·인종·명종이 그렇다.", "A", "high",
               [sil("wda_13202017_001", "○壬辰/上薨于永膺大君第東別宮。", "임금이 영응대군 집 동별궁에서 훙하다"),
                sil("wea_10205014_002", "上薨于康寧殿", "임금이 강녕전에서 훙하다"),
                sil("wha_10111028_004", "辰時, 上薨于紫薇堂。", "진시에 임금이 자미당에서 훙하다"),
                sil("wia_12512024_004", "上薨于大造殿", "임금이 대조전에서 훙하다"),
                sil("wka_13911015_012", "○酉時, 上薨于歡慶殿小寢。", "유시에 임금이 환경전 소침에서 훙하다"),
                sil("wla_10107001_001", "上薨于淸讌樓下小寢。", "임금이 청연루 아래 소침에서 훙하다"),
                sil("wma_12206028_002", "上薨于景福宮 養心堂。", "임금이 경복궁 양심당에서 훙하다")],
               qualifiers=q("1450/1608"),
               corpus_counts=[cc("上薨", 12, 13, {"wda": 1, "wea": 1, "wha": 1, "wia": 1, "wka": 1, "wla": 1, "wma": 2, "woa": 2, "wob": 2})]))
c.append(claim("c002", "practice", "물러난 왕(상왕·태상왕)의 죽음도 薨으로 적혔다: 태조(1408)·태종(1422)·세조(1468)는 '太上王薨', 정종(1419)은 '老上王薨'.", "A", "high",
               [sil("wca_10805024_002", "○太上王薨于別殿。", "태상왕이 별전에서 훙하다"),
                sil("wda_10109026_001", "○戊辰/老上王薨於仁德宮之正寢", "노상왕이 인덕궁 정침에서 훙하다"),
                sil("wda_10405010_001", "○丙寅/太上王薨于新宮", "태상왕이 신궁에서 훙하다"),
                sil("wga_11409008_001", "○甲子/太上王薨于壽康宮之正寢。", "태상왕이 수강궁 정침에서 훙하다")],
               qualifiers=q("1408/1468"),
               corpus_counts=[cc("太上王薨", 6, 6, {"wca": 2, "wda": 2, "wga": 1, "wha": 1})],
               note="Per adversarial review C8, the 1408 太上王薨 confirms the 薨 convention; it is not a counter-example."))
c.append(claim("c003", "practice", "효종(1659)부터 철종(1863)까지 모든 왕의 사망 기사는 '昇遐'로 적혔다: 효종·현종·숙종·경종·영조·정조·순조·헌종·철종.", "A", "high",
               [sil("wqa_11005004_001", "○甲子/上昇遐于大造殿。", "임금이 대조전에서 승하하다"),
                sil("wra_11508018_001", "昇遐于昌德宮齋廬。", "창덕궁 재려에서 승하하다"),
                sil("wsa_14606008_001", "○癸卯/上昇遐。", "임금이 승하하다"),
                sil("wta_10408025_001", "上昇遐于環翠亭", "임금이 환취정에서 승하하다"),
                sil("wua_15203005_001", "上昇遐于慶熙宮 集慶堂。", "임금이 경희궁 집경당에서 승하하다"),
                sil("wva_12406028_011", "上, 昇遐于昌慶宮之迎春軒", "임금이 창경궁 영춘헌에서 승하하다"),
                sil("wwa_13411013_011", "○亥時上昇遐于慶熙宮之會祥殿。", "해시에 임금이 경희궁 회상전에서 승하하다"),
                sil("wxa_11506006_009", "○午時, 上昇遐于昌德宮之重熙堂。", "오시에 임금이 창덕궁 중희당에서 승하하다"),
                sil("wya_11412008_008", "○卯時, 上, 昇遐于昌德宮之大造殿。", "묘시에 임금이 창덕궁 대조전에서 승하하다")],
               qualifiers=q("1659/1863"),
               corpus_counts=[cc("上昇遐", 14, 15, {"wda": 2, "wla": 1, "wqa": 1, "wrb": 1, "wsa": 2, "wsb": 1, "wta": 1, "wtb": 2, "wua": 1, "wwa": 1, "wxa": 1})],
               note="The string count understates: 정조 and 철종 entries read '上, 昇遐' (editorial comma), and the 세종 (2) and 인종 (1) hits are '太上昇遐' / '自上昇遐之日' in other contexts. The death-by-death reading, not the count, is the evidence."))
c.append(claim("c004", "change_event", "전환기는 1608–1659년이다. 선조(1608)의 경우 내전 하교의 인용문에는 '昇遐'가, 서술 기사에는 '上薨'이 쓰였고, 인조(1649)는 『인조실록』에서 '上升遐', 『효종실록』에서 '仁祖大王薨'으로 적혔다.", "A", "high",
               [sil("wna_14102001_019", "卽刻, 上在正寢昇遐。", "방금 상께서 정침에서 승하하셨다"),
                sil("woa_10002001_015", "上薨。", "임금이 훙하다"),
                sil("wpa_12705008_001", "○丙寅/上升遐于昌德宮之大造殿東寢。", "임금이 창덕궁 대조전 동침에서 승하하다"),
                sil("wqa_10005008_001", "○丙寅/仁祖大王薨于昌德宮之正殿", "인조대왕이 창덕궁 정전에서 훙하다")],
               qualifiers=q("1608/1659")))
c.append(claim("c005", "variation", "같은 죽음도 실록 편찬본마다 다르게 적혔다. 『현종실록』은 효종의 죽음을 '昇遐'로, 『현종개수실록』은 '孝宗大王薨'으로 적었다.", "A", "high",
               [sil("wra_10005004_001", "孝宗宣文章武神聖顯仁大王昇遐于昌德宮 大造殿。", "효종 … 대왕이 창덕궁 대조전에서 승하하다"),
                sil("wrb_10005004_001", "孝宗大王薨于昌德宮之大造殿。", "효종대왕이 창덕궁 대조전에서 훙하다")],
               qualifiers=q("1659"),
               counter_examples=[{"source_id": S, "locator": "wrb_10005004_001", "when": "1659", "quote_original": "孝宗大王薨于昌德宮之大造殿。", "read_method": "full_text",
                                  "note": "After 1659 the 현종개수실록 still writes 薨 for 효종: the formula depends on the compilation, not only on the year."}]))
c.append(claim("c006", "terminology", "'昇遐'라는 말 자체는 전 시기에 쓰였다. 예컨대 1469년 예종이 죽은 날 '즉위와 승하를 종묘에 고했다'. 바뀐 것은 사관의 서술 공식이지 어휘가 아니다.", "A", "high",
               [sil("wha_10111028_010", "○告卽位及昇遐于宗廟、永寧殿、永昌殿、社稷。", "즉위와 승하를 종묘·영녕전·영창전·사직에 고하다")],
               qualifiers=q("1392/1863"),
               corpus_counts=[cc("昇遐", 409, 483, {"waa": 1, "wda": 16, "wea": 3, "wfa": 5, "wga": 1, "wha": 2, "wia": 15, "wja": 23, "wka": 31, "wla": 7, "wma": 42, "wna": 27, "wnb": 5, "woa": 20, "wob": 20, "wpa": 11, "wqa": 6, "wra": 16, "wrb": 18, "wsa": 63, "wsb": 1, "wta": 8, "wtb": 5, "wua": 36, "wva": 8, "wwa": 12, "wxa": 3, "wya": 4}),
                              cc("升遐", 108, 117, {"waa": 2, "wca": 1, "wda": 14, "wea": 10, "wfa": 4, "wha": 1, "wia": 18, "wja": 21, "wka": 17, "wma": 6, "wna": 1, "wnb": 1, "woa": 1, "wpa": 3, "wqa": 3, "wra": 1, "wsa": 1, "wva": 2, "wwa": 1}),
                              cc("王薨", 56, 60, {"waa": 4, "wca": 3, "wda": 14, "wea": 2, "wfa": 2, "wga": 2, "wha": 3, "wia": 4, "wja": 2, "wka": 4, "wma": 6, "woa": 2, "wob": 3, "wqa": 1, "wrb": 1, "wua": 1, "wva": 1, "wxa": 1})]))
OUT["concept/cwl-con-hung-seungha"] = rec(
    "cwl-con-hung-seungha", "concept",
    {"ko": "훙과 승하 (왕의 죽음 기록)", "hanja": ["薨", "昇遐", "升遐"], "rr": "hung-seungha", "en": "Hung vs seungha: how the Sillok records a king's death, by period", "alt": ["훙서(薨逝)"]},
    ["language", "ritual", "government"],
    {"when": "1392/1863", "polity_status": "joseon_kingdom",
     "note": "Controversy explainer. Answers kocca_gap failure test row 3 (21세기 대군부인, 2026: '훙서' complaint; type UNFINDABLE), with that row's stated answer corrected by adversarial review C8. Covers the 실록 태조–철종 only; deposed rulers (단종, 연산군, 광해군) and the empire (崩) are outside it."},
    c, {"lang": "ko", "text": "실록의 왕 사망 기사 공식은 시기에 따라 바뀐다. 선조(1608)까지는 '上薨'(c001), 상왕·태상왕도 薨(c002); 효종(1659)부터 철종까지는 '昇遐'(c003). 1608–1659년은 섞여 있고(c004), 편찬본에 따라 다르기도 하다(c005). 昇遐라는 단어는 전 시기에 쓰였다(c006).",
        "based_on_claims": ["c001", "c002", "c003", "c004", "c005", "c006"]},
    conflicts=[{"conflict_id": "x001", "claim_ids": ["c003", "c005"], "nature": "terminology", "description": "효종's death: 昇遐 in 현종실록, 薨 in 현종개수실록.", "resolution": "open",
                "resolution_note": "Kept open: why the 개수실록 compilers (1677–83) chose 薨 is a question for a specialist.", "independent_sources": False}],
    gaps=[gap("g001", "How do the 실록 record the deaths of the deposed rulers 단종 (1457), 연산군 (1506) and 광해군 (1641)?", "A writer depicting them needs the term; the death-day search in P2 found no matching article on the dates tried.", ["실록 bulk XML, a date-independent search"], False, "Not a library item; a re-query."),
          gap("g002", "Did 고종 and 순종 deaths use 崩 under the empire?", "The expected imperial form is not attested in the searched corpus.", ["고종·순종실록 (data.go.kr 15053646)"], False, "Not a library item.")],
    common_misconceptions=[{"misconception_id": "m001", "popular_claim": "조선 왕의 죽음에 '훙서'를 쓰는 것은 틀렸다; 왕의 죽음은 '승하'다.", "where_seen": ["21세기 대군부인 (2026) complaint, https://v.daum.net/v/20260516185538912 ('훙서'라는 표현을 굳이 사용한 점에도 의문이 일었다), via the failure test row 3"],
                            "verdict": "period_shifted", "why": "The 실록 itself writes 上薨 for every reigning king who died from 세종 to 명종 and for 선조 in the 광해군일기; 昇遐 becomes the formula only from 1659.", "corrected_by_claims": ["c001", "c003"]},
                           {"misconception_id": "m002", "popular_claim": "1408년 태조의 '太上王薨'은 '훙 = 제후' 규칙의 반례이다.", "where_seen": ["This project's own failure test (research/kocca_gap/kocca_gap_failure_test_2026-12-04.md summary 5), refuted by adversarial review C8"],
                            "verdict": "wrong", "why": "A 제후-ranked king recorded with 薨 confirms the convention; the real finding is the period shift.", "corrected_by_claims": ["c002", "c003"]}],
    worldbuilding=[wb("w001", "setting_transfer_note", "In a setting drawn from early Joseon, a court record would say 薨 of a king; from the mid-17th century, 昇遐. Characters in speech may use 昇遐 in either period.", "interpretation", ["c001", "c003", "c006"], "A")])

# write (never over a record the owner has started reviewing)
for path, rr in OUT.items():
    p = ROOT / "dossier/records" / (path + ".json")
    if p.exists():
        old = json.loads(p.read_text(encoding="utf-8"))
        touched = old.get("review", {}).get("status") != "draft" or any(
            c.get("reviewed_by") or c.get("review", {}).get("status") != "draft" for c in old.get("claims", []))
        if touched or len(old.get("claims", [])) != len(rr["claims"]):
            print("SKIP (reviewed or edited since generation)", p.relative_to(ROOT))
            continue
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(json.dumps(rr, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print("wrote", p.relative_to(ROOT), len(rr["claims"]))
