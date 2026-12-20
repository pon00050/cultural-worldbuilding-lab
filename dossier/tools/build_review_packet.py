"""Generate the owner's review packet from files on disk. Nothing in it is typed in by hand.

Run:  python -B -I dossier/tools/build_review_packet.py <out_file>

Reads the current dossier records, every independent-check result under dossier/verification/, and the open items in
dossier/review_checklist.md. Writes one section per record, ordered by review effort (fewest flagged claims and open
checklist items first), so the owner can finish the cheap records first. Re-run it after any edit; it only reads.
"""
import importlib.util
import json
import re
import sys
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
VER = ROOT / "dossier" / "verification"
CHECKLIST = ROOT / "dossier" / "review_checklist.md"


def load(p):
    return json.loads(Path(p).read_text(encoding="utf-8"))


def status_module():
    spec = importlib.util.spec_from_file_location("cwl_status", ROOT / "status.py")
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


def verdicts():
    """claim ref -> (verdict, problem types, which check). Later checks override earlier ones for the same claim."""
    out = {}
    imap = load(VER / "item_map_2026-12-05.json")
    for f in sorted((VER / "results").glob("v*.json")):
        kind, ref = imap[f.stem]
        if kind == "real":
            d = load(f)
            out[ref] = (d["verdict"], [p["type"] for p in d["problems"]], "2026-12-05 check (Sonnet)")
    for ref, d in load(VER / "followup_corrections_2026-12-05.json").items():
        out[ref.split(" (")[0]] = (d["verdict"], [p["type"] for p in d.get("problems", [])], "2026-12-05 follow-up (Sonnet)")
    sub = VER / "triage_corrections_2026-12-07"
    if sub.exists():
        for f in sorted(sub.glob("*.json")):
            if "_attempt" in f.name:  # failed first attempts are kept as history; only the final check of a claim counts
                continue
            d = load(f)
            out[d["ref"]] = (d["verdict"], [p["type"] for p in d["problems"]], "2026-12-07 check (Opus)")
    return out


def checklist_items():
    """record_id -> open '- [ ]' lines in that record's section; and the cross-record sections."""
    per, general, cur, last = {}, [], None, None
    for line in CHECKLIST.read_text(encoding="utf-8").splitlines():
        m = re.match(r"^## (cwl-[a-z0-9-]+)", line)
        if m:
            cur, last = m.group(1), None
            per.setdefault(cur, [])
        elif line.startswith("## "):
            cur, last = None, None
        elif re.match(r"^\s*- \[ \]", line):
            bucket = per[cur] if cur else general
            bucket.append(line.strip()[6:])
            last = (bucket, len(bucket) - 1)
        elif line.strip() and line[:1] == " " and last and not line.lstrip().startswith("- "):
            bucket, i = last  # a wrapped continuation of the previous item
            bucket[i] += " " + line.strip()
        elif not line.strip():
            last = None
    return per, general


def live(c):
    return c.get("rank") != "deprecated" and c.get("review", {}).get("status") not in ("superseded", "retracted")


def main(out_file):
    st = status_module()
    current, _, _ = st.current_records()
    records = [(f, r) for f, r in current if "dossier" in f.parts]
    vd = verdicts()
    per, general = checklist_items()
    meta = load(ROOT / "dossier" / "deposit_metadata.json")["creators"][0]
    rows = []
    for f, r in records:
        rid = r["record_id"]
        claims = [c for c in r["claims"] if live(c)]
        flagged = [(c, vd.get(f"{rid}#{c['claim_id']}")) for c in claims]
        flagged = [(c, v) for c, v in flagged if not v or v[0] != "supported"]
        rows.append({"rid": rid, "f": f, "r": r, "claims": claims, "flagged": flagged, "items": per.get(rid, []),
                     "effort": len(flagged) + len(per.get(rid, []))})
    rows.sort(key=lambda x: (x["effort"], x["rid"]))

    L = ["# Owner review packet", "",
         f"Generated {date.today().isoformat()} by `dossier/tools/build_review_packet.py` from the records, `dossier/verification/` and "
         "`dossier/review_checklist.md`. **Do not edit; re-run it.** Every number below is computed from those files.", "",
         "## How to approve", "",
         "Read a record's section, then tell Claude `approve <record id>` (all of it) or `approve <record id> except c0xx` and Claude "
         "applies the change below and re-runs the checks. Or edit the JSON yourself.", "",
         "For each approved record the change is:", "",
         "1. Record level (`review` at the top of the record file): `\"status\": \"human_reviewed\"`, with today's date.",
         f"2. On each claim you checked, add `\"reviewed_by\": [{{\"name\": \"{meta['name']}\", \"orcid\": \"{meta['orcid']}\", "
         "\"role\": \"owner\", \"date\": \"<date>\"}]`.",
         "3. A correction is a new claim that `supersedes` the old one. Do not edit a claim in place. To reject a drafted correction, "
         "mark it `retracted` and restore the old claim's status.", "",
         "**What the checker is.** An AI model checked each claim against its source. It caught every planted error it could test, but "
         "it shares a model family with the drafter. It checks that the sources say what the claim says, not that the sources are right. "
         "Your read is the human check.", "",
         "## Order of review (fewest open items first)", "",
         "| # | Record | Live claims | Grades A/B/C/D | Not 'supported' by the checker | Open checklist items |", "|---|---|---|---|---|---|"]
    for n, x in enumerate(rows, 1):
        g = {k: sum(c["evidence_grade"] == k for c in x["claims"]) for k in "ABCD"}
        L.append(f"| {n} | `{x['rid']}` | {len(x['claims'])} | {g['A']}/{g['B']}/{g['C']}/{g['D']} | {len(x['flagged'])} | {len(x['items'])} |")
    if general:
        L += ["", "## Items that span records", ""] + [f"- [ ] {t}" for t in general]
    for n, x in enumerate(rows, 1):
        r = x["r"]
        L += ["", f"## {n}. `{x['rid']}`", "", f"File: `{x['f'].relative_to(ROOT).as_posix()}`. Record review state: `{r['review']['status']}`.", "",
              "**Summary (uses only the claims in `based_on_claims`):**", "", f"> {r['summary']['text']}", "",
              f"Based on: {', '.join(r['summary']['based_on_claims'])}", ""]
        if x["flagged"]:
            L += ["**Claims the checker did not mark 'supported' (read these closely):**", "",
                  "| Claim | Grade | Checker | Problem types | Statement |", "|---|---|---|---|---|"]
            for c, v in x["flagged"]:
                stmt = c["statement"].replace("|", "\\|").replace("\n", " ")
                L.append(f"| {c['claim_id']} | {c['evidence_grade']} | {v[0] + ' (' + v[2] + ')' if v else 'no check on file'} | "
                         f"{', '.join(v[1]) if v else ''} | {stmt[:220]}{'…' if len(stmt) > 220 else ''} |")
            L.append("")
        else:
            L += ["The checker marked every live claim 'supported'. Spot-check two (README, one-minute walkthrough).", ""]
        if x["items"]:
            L += ["**Open checklist items for this record:**", ""] + [f"- [ ] {t}" for t in x["items"]] + [""]
        gaps = [g for g in r.get("gaps", []) if g.get("status") != "closed"]
        if gaps:
            L += ["**Open gaps:** " + "; ".join(f"{g['gap_id']} ({'library visit' if g.get('needs_physical_access') else 'no visit needed'})" for g in gaps), ""]
        L.append(f"Approve with: `approve {x['rid']}`")
    Path(out_file).write_text("\n".join(L) + "\n", encoding="utf-8")
    print(f"wrote {out_file}: {len(rows)} records")


if __name__ == "__main__":
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    main(sys.argv[1])
