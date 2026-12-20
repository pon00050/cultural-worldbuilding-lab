"""Record the owner's approval of a dossier record. Run only on the owner's explicit instruction ("approve <record id>").

Run:  python -B -I dossier/tools/apply_owner_review.py <record_id> [--except c004 c007] [--note "text"]

For the record: review.status -> human_reviewed, dated today, with the owner's note. For every LIVE claim (not superseded, not
retracted, not in --except): review.status -> human_reviewed and a reviewed_by entry (name and ORCID from
dossier/deposit_metadata.json, role owner). Statements, citations and grades are never touched. Claims named in --except stay
as they are and are listed in the record's review notes as not reviewed. Prints what it changed; exit 1 if the record is unknown.
Every approval is appended to dossier/owner_review_log_2026-12.md so there is a dated trail of what the owner approved.
"""
import json
import sys
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
LOG = ROOT / "dossier" / "owner_review_log_2026-12.md"


def main(argv):
    rid = argv[0]
    exc, note, i = [], "", 1
    while i < len(argv):
        if argv[i] == "--except":
            i += 1
            while i < len(argv) and not argv[i].startswith("--"):
                exc.append(argv[i])
                i += 1
        elif argv[i] == "--note":
            note = argv[i + 1]
            i += 2
        else:
            sys.exit(f"unknown argument {argv[i]}")
    files = [f for f in (ROOT / "dossier" / "records").rglob("*.json") if json.loads(f.read_text(encoding="utf-8"))["record_id"] == rid]
    if len(files) != 1:
        print(f"record {rid} not found in dossier/records")
        return 1
    f = files[0]
    r = json.loads(f.read_text(encoding="utf-8"))
    me = json.loads((ROOT / "dossier" / "deposit_metadata.json").read_text(encoding="utf-8"))["creators"][0]
    today = date.today().isoformat()
    reviewer = {"name": me["name"], "orcid": me["orcid"], "role": "owner", "date": today}
    done, skipped = [], []
    for c in r["claims"]:
        if c["review"]["status"] in ("superseded", "retracted") or c.get("rank") == "deprecated":
            continue
        if c["claim_id"] in exc:
            skipped.append(c["claim_id"])
            continue
        c["review"]["status"] = "human_reviewed"
        c.setdefault("reviewed_by", [])
        if not any(x.get("name") == reviewer["name"] and x.get("date") == today for x in c["reviewed_by"]):
            c["reviewed_by"].append(dict(reviewer))
        done.append(c["claim_id"])
    unknown = [x for x in exc if x not in {c["claim_id"] for c in r["claims"]}]
    if unknown:
        sys.exit(f"--except names unknown claims: {unknown}")
    prev = r["review"].get("notes", "")
    extra = f" Owner approved on {today}." + (f" Not reviewed (exceptions): {', '.join(skipped)}." if skipped else "") + (f" Owner note: {note}" if note else "")
    r["review"] = {"status": "human_reviewed", "date": today, "notes": (prev + extra).strip()}
    f.write_text(json.dumps(r, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    if not LOG.exists():
        LOG.write_text("# Owner review log (December 2026)\n\nAppended by `dossier/tools/apply_owner_review.py`, one line per approval, never edited.\n\n", encoding="utf-8")
    with LOG.open("a", encoding="utf-8") as fh:
        fh.write(f"- {today} `{rid}`: approved {len(done)} live claims ({', '.join(done)})"
                 + (f"; exceptions left unreviewed: {', '.join(skipped)}" if skipped else "") + (f"; note: {note}" if note else "") + "\n")
    print(f"{rid}: record human_reviewed; claims approved: {', '.join(done)}" + (f"; left unreviewed: {', '.join(skipped)}" if skipped else ""))
    return 0


if __name__ == "__main__":
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    sys.exit(main(sys.argv[1:]))
