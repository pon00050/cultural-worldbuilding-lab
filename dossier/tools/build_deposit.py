"""Assemble the public deposit (solo package P4) from the files on disk. Nothing in it is typed in by hand.

Run:  python -B -I dossier/tools/build_deposit.py <out_dir>            draft build (always allowed)
      python -B -I dossier/tools/build_deposit.py <out_dir> --final    refuses unless every gate below passes

Gates for --final, each derived, never declared:
  - every dossier record is review.status human_reviewed (owner review, P2);
  - C6 (output licences) sits under a Decided heading in DECISIONS.md;
  - the validator reports 0 errors on the bundle;
  - every quoted source layer has its rights read at source (status.py deposit readiness);
  - the creator name and ORCID in deposit_metadata.json are filled in by the owner.
A draft build writes the same files with the open gates listed in DEPOSIT_STATUS.md. It never uploads anything.
"""
import hashlib
import importlib.util
import json
import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
META = ROOT / "dossier" / "deposit_metadata.json"


def load(p):
    return json.loads(Path(p).read_text(encoding="utf-8"))


def module(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


def main(out, final):
    status = module("cwl_status", ROOT / "status.py")
    validate = module("cwl_validate", ROOT / "schema" / "validate.py")
    meta = load(META)
    current, _, _ = status.current_records()
    records = [(f, r) for f, r in current if "dossier" in f.parts]
    cited = {ci["source_id"] for _, r in records for c in r["claims"] for ci in c.get("citations", [])}
    sources = [(p, load(p)) for p in sorted((ROOT / "schema" / "sources").glob("*.json")) if p.stem in cited]
    rep = validate.validate_bundle([(str(f), r) for f, r in records], [(str(p), s) for p, s in sources],
                                   cap=validate.DEFAULT_EXCERPT_CAP)
    rights_rows, rights_open = status.deposit_readiness(current)
    decisions = {i: s for i, s, _ in status.decisions()}
    reviewed = [r["record_id"] for _, r in records if r.get("review", {}).get("status") == "human_reviewed"]
    delegated = [r["record_id"] for _, r in records if "per Claude's recommendations" in r.get("review", {}).get("notes", "")]

    gates = [
        ("Owner review of every record (P2)", len(reviewed) == len(records), f"{len(reviewed)} of {len(records)} records human_reviewed"),
        ("Output licences decided (C6)", decisions.get("C6") == "decided", f"C6 is {decisions.get('C6', 'missing')} in DECISIONS.md"),
        ("Validator clean", not rep.errors, f"{len(rep.errors)} error(s), {len(rep.warnings)} warning(s)"),
        ("Rights read at source for every quoted layer", not rights_open, f"{len(rights_open)} open item(s)"),
        ("Creator name and ORCID filled in", all(c.get("name") and c.get("orcid") for c in meta["creators"]),
         "set in dossier/deposit_metadata.json by the owner"),
    ]
    open_gates = [g for g in gates if not g[1]]
    if final and open_gates:
        print("REFUSED: --final needs every gate to pass:")
        for name, _, detail in open_gates:
            print(f"  - {name}: {detail}")
        return 1

    out = Path(out)
    if out.exists() and any(out.iterdir()):
        sys.exit(f"{out} is not empty; give an empty or new directory")
    (out / "records").mkdir(parents=True)
    (out / "sources").mkdir()
    (out / "schema").mkdir()
    for f, r in records:
        shutil.copy2(f, out / "records" / f.name)
    for p, _ in sources:
        shutil.copy2(p, out / "sources" / p.name)
    for name in ("record_schema_v2.json", "source_schema_v2.json", "validate.py"):
        shutil.copy2(ROOT / "schema" / name, out / "schema" / name)

    live = [c for _, r in records for c in status.live(r["claims"])]
    grades = {g: sum(1 for c in live if c.get("evidence_grade") == g) for g in "ABCD"}
    superseded = sum(len(r["claims"]) for _, r in records) - len(live)
    models = sorted({c.get("provenance", {}).get("generated_by", {}).get("model") for c in live} - {None})
    sillok = next((s for p, s in sources if p.stem == "src-sillok-wonmun"), None)
    credit = next((l.get("attribution_text") for l in (sillok or {}).get("rights", []) if l.get("content_layer") == "original_text"), None)
    titles = {p.stem: s["title"] for p, s in sources}
    # Only layers the deposit actually quotes, except the openly licensed 실록 원문 (credited separately).
    quote_bases = sorted({(titles.get(sid, sid), basis, n) for sid, layer, n, mode, basis, ev, ok in rights_rows
                          if basis != "kogl"})
    lic = meta["licences"]
    L = [f"# {meta['title']}", "",
         f"Version {meta['version']}. {meta['description']}", "",
         "## Contents", "",
         f"- `records/`: {len(records)} records, {len(live)} live claims (grades A {grades['A']} · B {grades['B']} · "
         f"C {grades['C']} · D {grades['D']}); {superseded} superseded claims are kept in place as history.",
         f"- `sources/`: the {len(sources)} sources the records cite, each with its rights per content layer.",
         "- `schema/`: the JSON Schemas and `validate.py` (needs Python 3 and `jsonschema`). Check the deposit with "
         "`python schema/validate.py records/*.json --sources sources`.",
         "- `MANIFEST.sha256`: a checksum for every file.", "",
         "## How to check any claim in under a minute", "",
         "Open a record in `records/` and pick a claim. For a 실록 claim, `citations[].locator` is the article id and "
         "`quote_original` the verbatim 원문 span. Open `https://sillok.history.go.kr/id/<locator>` and find the span "
         "in the 원문. `qualifiers.when_original` gives the lunar date with its leap flag and the day 干支.", "",
         "## How sure is each claim", "",
         "Evidence grades: **A** primary source read in full text; **B** primary or secondary source read in full "
         "text; **C** read only as a summary, snippet or relayed quote; **D** a reasoned inference or a measured "
         "absence. Each claim also records how its source was read (`read_method`), who drafted it "
         "(`provenance.generated_by`) and how it was checked (`verification`).", "",
         "## Review state and AI use", "",
         f"Claims were drafted with AI models ({', '.join(models)}) and are labelled as such. Each record's "
         f"`review.status` says whether a human has reviewed it: {len(reviewed)} of {len(records)} records are "
         f"human_reviewed in this build. How the owner reviewed them differs: {len(delegated)} of the {len(records)} were approved on the "
         "drafter's recommendations after the corrections named in each record's `review.notes` (the owner delegated the decision), and "
         f"{len(records) - len(delegated)} were reviewed with the owner claim by claim in a chat walk-through. Read a record's `review.notes` "
         "for what was changed. The independent checks are by AI models of the same family as the drafter. Corrections are new claims that "
         "supersede old ones; nothing published is edited in place.", "",
         "## Rights", "",
         f"- 조선왕조실록 원문: 공공누리 제1유형 (인공지능 학습용). Credit: {credit or '(credit line missing)'}",
         "- Quotations from modern reference works are short excerpts (at most 200 characters each) used as quotation "
         "under 저작권법 §28 or the publisher's terms: "
         + "; ".join(f"{t} ({n} quote{'s' if n > 1 else ''}; {b})" for t, b, n in quote_bases) + ". Each source file "
         "records the terms read and the date.",
         "- No modern translation (국역) and no image is included. Images are linked, not copied.", "",
         "## Licence", "",
         (f"Facts and metadata: {lic['facts']}. The project's own prose: {lic['prose']}."
          if decisions.get("C6") == "decided" else
          f"**Not decided yet (owner decision C6).** Proposed: facts and metadata {lic['facts']}; the project's own "
          f"prose {lic['prose']}. This draft build must not be published."), "",
         "## Citation", "",
         "See `CITATION.cff`. The DOI is assigned at deposit.", ""]
    (out / "README.md").write_text("\n".join(L), encoding="utf-8")

    creators = [{"name": c.get("name") or "OWNER NAME (to be set)", **({"orcid": c["orcid"]} if c.get("orcid") else {})}
                for c in meta["creators"]]
    zen = {"title": meta["title"], "upload_type": "dataset", "description": meta["description"], "creators": creators,
           "version": meta["version"], "language": "kor", "keywords": meta["keywords"],
           "license": meta["zenodo_license_id"] if decisions.get("C6") == "decided" else "PENDING-C6"}
    (out / ".zenodo.json").write_text(json.dumps(zen, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    cff = ["cff-version: 1.2.0", f"title: \"{meta['title']}\"", f"version: \"{meta['version']}\"", "type: dataset",
           "message: \"If you use this dataset, please cite it as below.\"", "authors:"]
    for c in creators:
        cff.append(f"  - name: \"{c['name']}\"" + (f"\n    orcid: \"https://orcid.org/{c['orcid']}\"" if c.get("orcid") else ""))
    (out / "CITATION.cff").write_text("\n".join(cff) + "\n", encoding="utf-8")

    S = ["# Deposit status", "", "Generated by `dossier/tools/build_deposit.py`. Gates for a final build:", ""]
    S += [f"- [{'x' if ok else ' '}] {name}: {detail}" for name, ok, detail in gates]
    S += ["", "**This is a draft build. Do not publish it.**" if open_gates else "All gates pass.", ""]
    (out / "DEPOSIT_STATUS.md").write_text("\n".join(S), encoding="utf-8")

    files = sorted(p for p in out.rglob("*") if p.is_file() and p.name != "MANIFEST.sha256")
    (out / "MANIFEST.sha256").write_text("".join(f"{hashlib.sha256(p.read_bytes()).hexdigest()}  {p.relative_to(out).as_posix()}\n"
                                                 for p in files), encoding="utf-8")
    print(f"built {'FINAL' if not open_gates else 'DRAFT'} deposit in {out}: {len(records)} records, {len(sources)} sources; "
          f"open gates: {len(open_gates)}")
    for name, _, detail in open_gates:
        print(f"  - {name}: {detail}")
    return 0


if __name__ == "__main__":
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    sys.exit(main(args[0], "--final" in sys.argv))
