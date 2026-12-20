"""Parse the 실록 bulk zip (by path, read-only) into a JSONL index in tools/ dir output path.
Usage: python -I build_index.py <zip> <out.jsonl>
"""
import sys, zipfile, json, re
import xml.etree.ElementTree as ET

zp, out = sys.argv[1], sys.argv[2]
z = zipfile.ZipFile(zp)
n_art = 0
reigns = {}
with open(out, "w", encoding="utf-8") as fo:
    for name in sorted(z.namelist()):
        if not name.endswith(".xml"):
            continue
        raw = z.read(name).decode("utf-8")
        def _fix(m):
            v = m.group(1)
            c = int(v[1:], 16) if v[0] in "xX" else int(v)
            return "" if (c < 32 and c not in (9, 10, 13)) or 0xD800 <= c <= 0xDFFF or c > 0x10FFFF else m.group(0)
        raw = re.sub(r"&#([xX]?[0-9a-fA-F]+);", _fix, raw)
        root = ET.fromstring(raw)
        code = root.get("id", "")[:3]
        mt = root.find("./front/biblioData/title/mainTitle")
        if mt is not None and code not in reigns:
            reigns[code] = (mt.text or "").strip()
        for l4 in root.iter("level4"):
            ganji = None
            for d in l4.findall("./front/biblioData/date/dateOccured"):
                if d.get("type") == "간지":
                    ganji = (d.text or "").strip()
            for l5 in l4.findall("level5"):
                date = None
                d = l5.find("./front/biblioData/date/dateOccured")
                if d is not None:
                    date = d.get("date")
                h = l5.find("./front/biblioData/title/mainTitle")
                paras = []
                for p in l5.findall("./text/content/paragraph"):
                    paras.append("".join(p.itertext()).strip())
                fo.write(json.dumps({"id": l5.get("id"), "date": date, "ganji": ganji, "file": name,
                                     "head": (h.text or "").strip() if h is not None else "",
                                     "text": "\n".join(re.sub(r"\s+", " ", x) for x in paras)}, ensure_ascii=False) + "\n")
                n_art += 1
        # 총서 etc. without level4
        if name.endswith("_000.xml"):
            for l5 in root.iter("level5"):
                pass
print("articles", n_art)
print(json.dumps(reigns, ensure_ascii=False))
