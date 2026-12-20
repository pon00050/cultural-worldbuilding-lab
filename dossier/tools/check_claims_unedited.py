"""Check that no claim was edited in place since a snapshot (the dossier rule: correct by superseding, never by editing).

Run:  python -B -I dossier/tools/check_claims_unedited.py <snapshot_records_dir>

The snapshot is a copy of dossier/records/ taken before a run. For every claim that existed in the snapshot, the live record
must hold the same statement, citations, evidence grade, confidence, qualifiers and value. The only allowed change is
review.status moving to 'superseded' (or 'retracted'), and then only when some live claim names it in `supersedes`/`retracts`.
Also fails if any record or claim became 'human_reviewed' or 'published': only the owner sets that. The one exception is an
approval written by dossier/tools/apply_owner_review.py, which logs it in dossier/owner_review_log_2026-12.md (record id and the
claim ids approved); only those records and claims may move to human_reviewed. Exit 1 on any violation.
"""
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
LIVE = ROOT / "dossier" / "records"
FROZEN = ("statement", "citations", "evidence_grade", "confidence", "qualifiers", "value", "field", "rank")
OWNER_ONLY = ("human_reviewed", "published")


LOG = ROOT / "dossier" / "owner_review_log_2026-12.md"


def approvals():
    """record id -> set of claim ids the owner approved, from the log written by apply_owner_review.py."""
    out = {}
    if LOG.exists():
        for line in LOG.read_text(encoding="utf-8").splitlines():
            m = re.match(r"- \S+ `([^`]+)`: approved \d+ live claims \(([^)]*)\)", line)
            if m:
                out.setdefault(m.group(1), set()).update(x.strip() for x in m.group(2).split(",") if x.strip())
    return out


def records(d):
    return {p.relative_to(d).as_posix(): json.loads(p.read_text(encoding="utf-8")) for p in sorted(Path(d).rglob("*.json"))}


def main(snap):
    old, new, bad, ok = records(snap), records(LIVE), [], approvals()
    for path, o in old.items():
        n = new.get(path)
        if n is None:
            bad.append(f"{path}: record file is missing from the live tree")
            continue
        targets = {x.get("supersedes", {}).get("claim_ref") for x in n["claims"]} | {x.get("retracts", {}).get("claim_ref") for x in n["claims"]}
        live = {c["claim_id"]: c for c in n["claims"]}
        for c in o["claims"]:
            m = live.get(c["claim_id"])
            if m is None:
                bad.append(f"{path}#{c['claim_id']}: claim deleted")
                continue
            for k in FROZEN:
                if c.get(k) != m.get(k):
                    bad.append(f"{path}#{c['claim_id']}: '{k}' was edited in place")
            if c["review"]["status"] != m["review"]["status"]:
                owner_ok = m["review"]["status"] == "human_reviewed" and c["claim_id"] in ok.get(n["record_id"], set())
                if not (owner_ok or (m["review"]["status"] in ("superseded", "retracted") and c["claim_id"] in targets)):
                    bad.append(f"{path}#{c['claim_id']}: review.status {c['review']['status']} -> {m['review']['status']} without a superseding claim")
    for path, n in new.items():
        if n["review"]["status"] in OWNER_ONLY and n["record_id"] not in ok:
            bad.append(f"{path}: record review.status is {n['review']['status']} (owner only)")
        for c in n["claims"]:
            if c["review"]["status"] in OWNER_ONLY and c["claim_id"] not in ok.get(n["record_id"], set()) and not (old.get(path) and any(x["claim_id"] == c["claim_id"] and x["review"]["status"] == c["review"]["status"] for x in old[path]["claims"])):
                bad.append(f"{path}#{c['claim_id']}: claim review.status {c['review']['status']} (owner only)")
    added = sum(len(n["claims"]) - len(old[p]["claims"]) for p, n in new.items() if p in old)
    print(f"checked {len(old)} records against the snapshot; {added} claim(s) added; {len(bad)} violation(s)")
    for b in bad:
        print("  -", b)
    return 1 if bad else 0


if __name__ == "__main__":
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    sys.exit(main(sys.argv[1]))
