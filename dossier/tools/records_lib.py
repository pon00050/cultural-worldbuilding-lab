"""Which copy of each record is current. Shared by status.py (private repo) and build_site.py (both repos), so the public
copy can build its pages without status.py, which checks the private repo's own folders.

Rule: when two v2 files share a record_id, the current one is the file whose record_provenance.ported_from names the
other. Stdlib only.
"""
import json
from pathlib import Path


def load_json(p):
    return json.loads(Path(p).read_text(encoding="utf-8"))


def record_dirs(root):
    root = Path(root)
    return [root / "dossier" / "records", root / "schema" / "examples"]  # v2 records only; v1 stays in research/


def current_records(root, dirs=None):
    """Returns (current, shadowed, ambiguous): current is [(file, record)], shadowed is [(old_file, current_file)],
    ambiguous is [(record_id, [relative paths])]."""
    root = Path(root).resolve()

    def rel(p):
        return Path(p).resolve().relative_to(root).as_posix()

    by_id = {}
    for d in dirs or record_dirs(root):
        for f in sorted(Path(d).rglob("*.json")):
            r = load_json(f)
            by_id.setdefault(r["record_id"], []).append((f, r))
    current, shadowed, ambiguous = [], [], []
    for rid, copies in sorted(by_id.items()):
        if len(copies) == 1:
            current.append(copies[0])
            continue
        named = {(r.get("record_provenance") or {}).get("ported_from", "").split(" ")[0] for _, r in copies}
        heads = [(f, r) for f, r in copies if rel(f) not in named]
        if len(heads) == 1:
            current.append(heads[0])
            shadowed += [(f, heads[0][0]) for f, _ in copies if f != heads[0][0]]
        else:
            ambiguous.append((rid, [rel(f) for f, _ in copies]))
            current.append(copies[0])
    return current, shadowed, ambiguous
