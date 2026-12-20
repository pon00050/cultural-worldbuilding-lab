"""Check every quote: 실록 quotes verbatim in the cited article; web quotes verbatim in the stripped page."""
import sys, json, re, html, glob
sys.stdout.reconfigure(encoding="utf-8")
root, idx, webdir = sys.argv[1], sys.argv[2], sys.argv[3]
need = {}
recs = glob.glob(root + r"\dossier\records\*\*.json")
for f in recs:
    r = json.load(open(f, encoding="utf-8"))
    for c in r["claims"]:
        for ct in c.get("citations", []):
            if ct["source_id"] == "src-sillok-wonmun":
                need.setdefault(ct["locator"], []).append((r["record_id"], c["claim_id"], ct["quote_original"]))
        for ce in c.get("counter_examples", []):
            need.setdefault(ce["locator"], []).append((r["record_id"], c["claim_id"] + "/cx", ce["quote_original"]))
arts = {}
for l in open(idx, encoding="utf-8"):
    d = json.loads(l)
    if d["id"] in need: arts[d["id"]] = d["text"]
bad = 0; n = 0
for aid, qs in need.items():
    for rid, cid, qq in qs:
        n += 1
        if aid not in arts or qq not in arts[aid]:
            bad += 1; print("MISS", rid, cid, aid, qq)
pages = {"src-encykorea-myeollyugwan": "myeon.html", "src-encykorea-geojunggi": "geo.html", "src-sillokwiki-myeollyugwan": "swmyeon.html", "src-sillokwiki-hwaseong": "swhs.html"}
txt = {}
for k, v in pages.items():
    t = open(webdir + "\\" + v, encoding="utf-8", errors="replace").read()
    t = re.sub(r"(?is)<(script|style).*?</\1>", "", t); t = re.sub(r"<[^>]+>", " ", t); t = html.unescape(t); txt[k] = re.sub(r"\s+", " ", t)
w = 0
for f in recs:
    r = json.load(open(f, encoding="utf-8"))
    for c in r["claims"]:
        for ct in c.get("citations", []):
            if ct["source_id"] in txt and ct["read_method"] == "full_text":
                w += 1
                if ct["quote_original"] not in txt[ct["source_id"]]:
                    bad += 1; print("WEBMISS", r["record_id"], c["claim_id"], ct["quote_original"][:60])
print(f"sillok quotes checked {n}, web quotes checked {w}, misses {bad}")
sys.exit(1 if bad else 0)
