"""Generate the static site from the records and the source registry only (solo package P5).

Run:  python -B -I dossier/tools/build_site.py <out_dir>                      every current record (local preview)
      python -B -I dossier/tools/build_site.py <out_dir> --released-only      only records in a published release (the public site)
      [--base https://pon00050.github.io/cultural-worldbuilding-lab/]

Nothing is typed by hand: every number, grade, quote, date and link comes from the files. Each record page carries a
banner with the record's real review mode, and every claim added after the record's release is tagged as a draft. Rights:
실록 원문 quotes (KOGL Type 1) are shown in full with the credit line; quotes from other sources appear only as the excerpts
already stored in the records (at most 200 characters, D5); no 국역 and no image is included.

Also writes disclosure.html, corrections.html (derived from the superseding claims), sitemap.xml (lastmod from record
dates, never today's date, so a rebuild on another day changes nothing) and SHA256SUMS.txt. All files are written with LF.
Writes into <out_dir> only and never touches the project's `site/` folder (status.py counts site/*.html as P5).
"""
import hashlib
import html
import importlib.util
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
E = html.escape
SITE_NAME = "Cultural Worldbuilding Lab"
DEFAULT_BASE = "https://pon00050.github.io/cultural-worldbuilding-lab/"
REPO_URL = "https://github.com/pon00050/cultural-worldbuilding-lab"
GOATCOUNTER = '<script data-goatcounter="https://pon00050.goatcounter.com/count" async src="https://gc.zgo.at/count.js"></script>'
# Release DOI -> (version, release date). A claim created after its record's release date is not in that release.
RELEASES = {"10.5281/zenodo.24916323": ("v0.1.0", "2026-12-07")}

CSS = """
:root{--bg:#f7f8f6;--sheet:#fff;--ink:#15202b;--ink2:#4d5a66;--rule:#dde2df;--accent:#256abf;--warn:#9a5b00;--warn-bg:#fbf0dc;--ok:#2b7a4b;--ok-bg:#e4f2ea}
@media (prefers-color-scheme:dark){:root{--bg:#14171c;--sheet:#1b1f26;--ink:#e8ecef;--ink2:#b4bec7;--rule:#2c323b;--accent:#86b6ef;--warn:#e9b261;--warn-bg:#2e2416;--ok:#6cc596;--ok-bg:#17291f}}
*{box-sizing:border-box}body{margin:0;background:var(--bg);color:var(--ink);font:16px/1.65 "Noto Sans KR","Malgun Gothic",system-ui,sans-serif}
main{max-width:860px;margin:0 auto;padding:24px 16px 64px}a{color:var(--accent)}h1{font-size:1.7rem;line-height:1.25;margin:.2em 0}
h2{font-size:1.15rem;margin:2em 0 .5em}.banner{padding:12px 16px;border-radius:8px;font-size:.95rem;margin:16px 0}
.draft{background:var(--warn-bg);color:var(--warn)}.rev{background:var(--ok-bg);color:var(--ok)}
.meta{color:var(--ink2);font-size:.9rem}.claim{background:var(--sheet);border:1px solid var(--rule);border-radius:8px;padding:14px 16px;margin:12px 0}
.claim.dead{opacity:.6}.claim.new{border-color:var(--warn)}.tag{display:inline-block;font-size:.78rem;border:1px solid var(--rule);border-radius:4px;padding:0 6px;margin-right:6px;color:var(--ink2)}
.tag.new{color:var(--warn);border-color:var(--warn)}
blockquote{margin:8px 0;padding:6px 12px;border-left:3px solid var(--rule);color:var(--ink2);overflow-wrap:anywhere}
table{border-collapse:collapse;width:100%;font-size:.92rem}td,th{border-bottom:1px solid var(--rule);padding:6px 8px;text-align:left;vertical-align:top}
.credit{font-size:.85rem;color:var(--ink2);border-top:1px solid var(--rule);margin-top:40px;padding-top:12px}
footer{font-size:.85rem;color:var(--ink2);margin-top:16px}
"""


def load(p):
    return json.loads(Path(p).read_text(encoding="utf-8"))


def records_lib():
    spec = importlib.util.spec_from_file_location("cwl_records_lib", Path(__file__).with_name("records_lib.py"))
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


def write(path, text):
    with open(path, "w", encoding="utf-8", newline="\n") as fh:
        fh.write(text)


def release_of(rec):
    doi = (rec.get("release") or {}).get("release_doi")
    return (doi, *RELEASES[doi]) if doi in RELEASES else (doi, None, None)


def claim_date(c):
    p = c.get("provenance") or {}
    return (p.get("created_at") or (p.get("generated_by") or {}).get("date") or "")[:10]


def clip(s, n=300):
    return s if len(s) <= n else s[:n].rstrip() + "…"


def is_dead(c):
    return c.get("rank") == "deprecated" or (c.get("review") or {}).get("status") in ("superseded", "retracted")


def after_release(rec, c):
    """True when the claim was created after the release its record belongs to, so the release does not contain it."""
    _, _, rdate = release_of(rec)
    return bool(rdate and claim_date(c) and claim_date(c) > rdate)


def label_of(rec):
    lb = rec.get("labels", {})
    return " ".join(x for x in (lb.get("ko"), " / ".join(lb.get("hanja", []))) if x) or rec["record_id"]


def record_lastmod(rec):
    dates = [claim_date(c) for c in rec["claims"] if claim_date(c)]
    dates.append((rec.get("review") or {}).get("date", "")[:10])
    return max(d for d in dates if d)


def head(title, desc, canonical):
    return (f'<!doctype html><html lang="ko"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">'
            f"<title>{E(title)}</title><meta name=\"description\" content=\"{E(desc)}\">"
            f'<link rel="canonical" href="{E(canonical)}">{GOATCOUNTER}<style>{CSS}</style></head><body><main>')


def footer():
    return (f'<footer><a href="./">All records</a> · <a href="disclosure.html">How this was made (disclosure)</a> · '
            f'<a href="corrections.html">Corrections</a> · <a href="{REPO_URL}">Source, data and checks on GitHub</a> · '
            '<a href="https://pon00050.github.io/">Jisoo Yi</a></footer></main></body></html>')


def review_banner(rec):
    """(css class, text): states the real review mode of the record. Never claims more than the review log supports."""
    st = rec["review"]["status"]
    notes = rec["review"].get("notes", "")
    checks = ("Claims were drafted by AI models (Anthropic). Each was checked against its cited source by a second model of the same family "
              "and, on 2026-12-10, by a model of another family (Google Gemini).")
    if st != "human_reviewed":
        return "draft", (f"<strong>Draft, not reviewed by a human.</strong> {checks} "
                         "Treat it as a lead to verify against the cited source, not as a finding.")
    if "per Claude's recommendations" in notes:
        how = "approved by the owner on the drafter's recommendation, after the corrections named in the record's review notes"
    else:
        how = "reviewed with the owner claim by claim in a chat walk-through"
    new = [c for c in rec["claims"] if not is_dead(c) and (c.get("review") or {}).get("status") != "human_reviewed"]
    extra = (f" <strong>{len(new)} claim(s) on this page were added after that review and are not yet reviewed</strong>; "
             "they are marked draft.") if new else ""
    return "rev", (f"<strong>Reviewed by a human ({E(st)}):</strong> {how}. {checks} "
                   f"<strong>No expert has reviewed this record.</strong>{extra}")


def link_for(ci, sources):
    if ci.get("source_id") == "src-sillok-wonmun" and ci.get("locator"):
        return f"https://sillok.history.go.kr/id/{ci['locator']}"
    return sources.get(ci.get("source_id"), {}).get("url")


def page(rec, sources, credit, base):
    doi, ver, _ = release_of(rec)
    lb = rec.get("labels", {})
    label = label_of(rec)
    title = f"{label}: {lb.get('en') or rec['record_id']} | {SITE_NAME}"
    desc = " ".join(rec["summary"]["text"].split())
    desc = desc if len(desc) <= 160 else desc[:157].rstrip() + "…"
    changed = any(after_release(rec, c) for c in rec["claims"])
    out = [head(title, desc, f"{base}{rec['record_id']}.html"),
           f'<p class="meta">{SITE_NAME}: Jeongjo-era records · {E(rec["kind"])} · <code>{E(rec["record_id"])}</code></p>',
           f"<h1>{E(label)}</h1>",
           f'<p class="meta">{E(lb.get("en", ""))}</p>' if lb.get("en") else ""]
    if doi:
        out.append(f'<p class="meta">Published in release {E(ver or "")} <a href="https://doi.org/{E(doi)}">{E(doi)}</a>, the citable copy. '
                   + ("<strong>This page now differs from that release:</strong> claims marked draft were added after it. " if changed else "")
                   + "This page is generated from the record file.</p>")
    cls, text = review_banner(rec)
    out += [f'<div class="banner {cls}">{text}</div>', f"<h2>Summary</h2><p>{E(rec['summary']['text'])}</p><h2>Claims</h2>"]
    for c in rec["claims"]:
        dead, new = is_dead(c), after_release(rec, c) and not is_dead(c)
        st = (c.get("review") or {}).get("status", "")
        out.append(f'<div class="claim{" dead" if dead else ""}{" new" if new else ""}" id="{E(c["claim_id"])}">'
                   f'<span class="tag">{E(c["claim_id"])}</span><span class="tag">grade {E(c["evidence_grade"])}</span>'
                   f'<span class="tag">{E(st)}</span><span class="tag">{E(c["field"])}</span>'
                   + (f'<span class="tag new">added {E(claim_date(c))}, after {E(ver or "the release")}; not yet reviewed</span>' if new and st != "human_reviewed" else "")
                   + f"<p>{E(c['statement'])}</p>")
        when = c.get("qualifiers", {}).get("when")
        if when:
            out.append(f'<p class="meta">Period: {E(str(when))}</p>')
        if c.get("supersedes"):
            out.append(f'<p class="meta">Supersedes {E(c["supersedes"]["claim_ref"])}: {E(clip(c["supersedes"]["reason"]))}</p>')
        for ci in c.get("citations", []):
            url = link_for(ci, sources)
            ref = f'{E(ci.get("source_id", "?"))} · {E(ci.get("locator", ""))}'
            q = ci.get("quote_original")
            out.append("<blockquote>" + (f'<a href="{E(url)}">{ref}</a>' if url else ref) + (f"<br>{E(q)}" if q else "") + "</blockquote>")
        out.append("</div>")
    out.append(f'<p class="credit">{E(credit)}<br>Facts and metadata: CC0 1.0. The project\'s own prose: CC BY 4.0. '
               "No modern translation (국역) and no image is reproduced here.</p>")
    out.append(footer())
    return "\n".join(out)


def index_page(current, credit, base):
    rows = []
    for _, rec in current:
        cls, _ = review_banner(rec)
        state = "human-reviewed" if cls == "rev" else "draft (not reviewed)"
        live = [c for c in rec["claims"] if not is_dead(c)]
        pending = [c for c in live if (c.get("review") or {}).get("status") != "human_reviewed"]
        rows.append(f'<li><a href="{E(rec["record_id"])}.html">{E(label_of(rec))}</a> '
                    f'<span class="meta">{E(rec.get("labels", {}).get("en", ""))} ({E(rec["kind"])}, {len(live)} live claims, {state}'
                    + (f"; {len(pending)} later claim(s) not yet reviewed" if pending and cls == "rev" else "") + ")</span></li>")
    dois = sorted({release_of(r)[0] for _, r in current if release_of(r)[0]})
    reviewed = [r for _, r in current if r["review"]["status"] == "human_reviewed"]
    delegated = [r for r in reviewed if "per Claude's recommendations" in r["review"].get("notes", "")]
    unreviewed = len(current) - len(reviewed)
    mode = (f"Drafted and checked by AI models. Of the {len(reviewed)} human-reviewed records, {len(reviewed) - len(delegated)} were walked through with the owner "
            f"claim by claim and {len(delegated)} were approved on the drafter's recommendation; no expert has reviewed any of them."
            + (f" The other {unreviewed} pages are examples that no human has reviewed: not findings." if unreviewed else ""))
    rel = " · ".join(f'<a href="https://doi.org/{E(d)}">{E(RELEASES.get(d, (d,))[0])}: {E(d)}</a>' for d in dois)
    desc = ("Source-cited records on Jeongjo-era Korea (Hwaseong 1795 and three disputed points of historical accuracy): every claim links to the "
            "조선왕조실록 article it rests on, with an evidence grade and its review state.")
    return (head(f"{SITE_NAME}: source-cited records on Jeongjo-era Korea", desc, base)
            + f"<h1>{SITE_NAME}</h1>"
            + '<p class="lede">Source-cited records on Jeongjo-era Korea, for people who write, film, design or teach about it. Each claim links to the '
              "조선왕조실록 article or source it rests on, with its period, an evidence grade and its review state.</p>"
            + (f'<p class="meta">Citable release: {rel} (facts and metadata CC0 1.0, the project\'s own prose CC BY 4.0).</p>' if rel else "")
            + f'<div class="banner draft">{E(mode)} See <a href="disclosure.html">how this was made</a>.</div>'
            + f"<h2>Records</h2><ul>{''.join(rows)}</ul>"
            + f'<p class="credit">{E(credit)}</p>' + footer())


def disclosure_page(current, credit, base):
    reviewed = [r for _, r in current if r["review"]["status"] == "human_reviewed"]
    rows = []
    for _, rec in current:
        cls, _ = review_banner(rec)
        notes = rec["review"].get("notes", "")
        mode = ("not reviewed by a human" if cls != "rev" else
                "approved on the drafter's recommendation" if "per Claude's recommendations" in notes else "walked through claim by claim with the owner")
        rows.append(f'<tr><td><a href="{E(rec["record_id"])}.html">{E(label_of(rec))}</a></td><td>{E(mode)}</td>'
                    f'<td>{E((rec["review"].get("date") or "")[:10])}</td></tr>')
    body = f"""<h1>How this was made</h1>
<p class="meta">Disclosure for {SITE_NAME}. Owner and accountable author: Yi, Jisoo (이지수), ORCID
<a href="https://orcid.org/0009-0008-1426-605X">0009-0008-1426-605X</a>.</p>
<h2>Who wrote the claims</h2>
<p>AI models drafted every claim: Anthropic's claude-opus-5-5 and claude-sonnet-5-5. AI is a tool here, not an author; the owner is accountable for
what is published. Every quotation was re-found in its source text (the official 실록 bulk text, or the cited page) before it was kept.</p>
<h2>How the claims were checked</h2>
<ul><li>A second Anthropic model read every claim against its cited source. Copies of real claims with one planted error each were mixed in
under opaque ids to test whether the check catches errors.</li>
<li>On 2026-12-10 the same check was re-run with a model from another company (Google gemini-4-neon), to catch errors both Anthropic models
might share. Three claims it flagged were corrected; the corrections are listed on the <a href="corrections.html">corrections page</a> and are
not yet reviewed.</li>
<li>The prompts, every verdict and the scoring scripts are in the <a href="{REPO_URL}">repository</a> under <code>dossier/verification/</code>.</li></ul>
<h2>Who reviewed what</h2>
<p>No historian or other expert has reviewed these records. Human review was done by the owner, record by record:</p>
<table><tr><th>Record</th><th>Review</th><th>Date</th></tr>{''.join(rows)}</table>
<p class="meta">{len(reviewed)} of {len(current)} records shown here are human-reviewed. Review status is recorded per claim in each record file;
claims added after a review are marked draft on their pages.</p>
<h2>What is reproduced, and the rights</h2>
<ul><li>조선왕조실록 원문 quotes are reproduced in full under 공공누리 제1유형 (KOGL Type 1), with the credit line below.</li>
<li>Quotes from other sources (encyclopedias, research articles, reference sites) are short excerpts of at most 200 characters, with a link to
the source.</li>
<li>No modern Korean translation (국역) and no image is reproduced.</li>
<li>Licences: facts and metadata CC0 1.0; the project's own prose CC BY 4.0; code MIT.</li></ul>
<h2>Visit counts</h2>
<p>Page visits are counted with <a href="https://www.goatcounter.com">GoatCounter</a>, an open-source counter that sets no cookies and does not
identify individual visitors. It keeps only totals: which pages were viewed, the referring site, and summaries of browser, screen size and
country.</p>
<h2>Errors</h2>
<p>If you find an error, please open an issue in the <a href="{REPO_URL}/issues">repository</a>. Corrections are made by adding a new claim that
supersedes the old one; the old claim stays visible, and both appear on the <a href="corrections.html">corrections page</a>.</p>
<p class="credit">{E(credit)}</p>"""
    desc = ("How the Cultural Worldbuilding Lab records were made: AI drafting, cross-model checking with planted errors, the owner's review by "
            "record, rights and licences, and visit counting.")
    return head(f"How this was made (disclosure) | {SITE_NAME}", desc, f"{base}disclosure.html") + body + footer()


def corrections_page(current, base):
    rows = []
    for _, rec in current:
        for c in rec["claims"]:
            sup = c.get("supersedes")
            if not sup:
                continue
            old = sup["claim_ref"].split("#")[-1]
            st = (c.get("review") or {}).get("status", "")
            when = "after " + release_of(rec)[1] if after_release(rec, c) else "before " + (release_of(rec)[1] or "release")
            state = ("pending: not yet reviewed" if st != "human_reviewed" else "reviewed")
            if st == "superseded":
                state = "itself superseded later"
            rows.append((claim_date(c), f'<tr><td>{E(claim_date(c))}</td><td><a href="{E(rec["record_id"])}.html#{E(c["claim_id"])}">{E(label_of(rec))} '
                         f'{E(c["claim_id"])}</a> replaces {E(old)}</td><td>{E(when)}</td><td>{E(state)}</td>'
                         f'<td>{E(clip(sup.get("reason", "")))}</td></tr>'))
    rows.sort(key=lambda x: x[0], reverse=True)
    body = (f"<h1>Corrections</h1><p>Claims are never edited in place. A correction is a new claim that supersedes the old one; the old claim stays "
            "on the record page, greyed out. This log is generated from the record files. Corrections made before a release are part of that "
            "release; corrections made after it will be in the next one.</p>"
            "<table><tr><th>Date</th><th>Claim</th><th>Release</th><th>State</th><th>Why</th></tr>" + "".join(r for _, r in rows) + "</table>")
    desc = "Every correction to the Cultural Worldbuilding Lab records: which claim replaced which, when, why, and whether it has been reviewed."
    return head(f"Corrections | {SITE_NAME}", desc, f"{base}corrections.html") + body + footer()


def main(argv):
    out_dir = argv[0]
    released_only = "--released-only" in argv
    base = argv[argv.index("--base") + 1] if "--base" in argv else DEFAULT_BASE
    current, _, ambiguous = records_lib().current_records(ROOT)
    if ambiguous:
        sys.exit(f"ambiguous record copies: {ambiguous}")
    if released_only:
        current = [(f, r) for f, r in current if release_of(r)[0]]
    sources = {p.stem: load(p) for p in (ROOT / "schema" / "sources").glob("*.json")}
    layer = next(l for l in sources["src-sillok-wonmun"]["rights"] if l["content_layer"] == "original_text")
    credit = layer["attribution_text"]
    out = Path(out_dir)
    out.mkdir(parents=True, exist_ok=True)
    lastmods = {}
    for _, rec in current:
        write(out / f"{rec['record_id']}.html", page(rec, sources, credit, base))
        lastmods[f"{base}{rec['record_id']}.html"] = record_lastmod(rec)
    newest = max(lastmods.values())
    write(out / "index.html", index_page(current, credit, base))
    write(out / "disclosure.html", disclosure_page(current, credit, base))
    write(out / "corrections.html", corrections_page(current, base))
    for u in (base, f"{base}disclosure.html", f"{base}corrections.html"):
        lastmods[u] = newest
    urls = "".join(f"<url><loc>{E(u)}</loc><lastmod>{m}</lastmod></url>" for u, m in sorted(lastmods.items()))
    write(out / "sitemap.xml", f'<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">{urls}</urlset>\n')
    sums = [f"{hashlib.sha256(p.read_bytes()).hexdigest()}  {p.name}" for p in sorted(out.iterdir()) if p.is_file() and p.name != "SHA256SUMS.txt"]
    write(out / "SHA256SUMS.txt", "\n".join(sums) + "\n")
    print(f"wrote {len(current)} record pages, index, disclosure, corrections, sitemap ({len(lastmods)} URLs) and SHA256SUMS to {out}")


if __name__ == "__main__":
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    main(sys.argv[1:])
