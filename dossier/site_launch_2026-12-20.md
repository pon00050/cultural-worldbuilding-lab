# Site launch: Cultural Worldbuilding Lab on pon00050.github.io (2026-12-20)

A dated record. The owner approved the launch plan in chat on 2026-12-20 ("Please proceed as per your recommendation. I approve all."),
after reviewing the local build, the homepage card text, and the plan to delete the exposed Gemini key.

## What went live

| Item | Value |
|---|---|
| Site | https://pon00050.github.io/cultural-worldbuilding-lab/ (8 record pages from release v0.1.0, index, disclosure, corrections; sitemap with 11 URLs; SHA256SUMS) |
| Public repository | https://github.com/pon00050/cultural-worldbuilding-lab (fresh history, first commit 2db72ae; 404 files) |
| Build | `.github/workflows/site.yml`: leak scan with controls, validator (8 records, 105 claims, 0 errors), negative controls (32/32, 6/6), `build_site.py --released-only`, GitHub Pages. First run 50581346766: success |
| Homepage card | pon00050/pon00050.github.io commit a56b783 (card, Recent line, corrections-log link, footer date) |
| Search discovery | index-sync run 50581498163 (push): success. robots.txt lists the sitemap; all 11 URLs recorded in IndexNow state |
| Guideline audit | root `audit.py` against the live site: 11 URLs, 0 errors, 0 warnings. Control: a copy with 3 planted defects gave 3 errors |
| Checks on the live site | all 11 URLs return 200; an unreleased example page (`cwl-con-hopae.html`) returns 404, as intended |

## Not published

The working repository stays private, renamed `pon00050/cultural-worldbuilding-lab-desk`. Left out of the public copy: the private folders (proposals and correspondence,
sources, research notes), `status.py`, `.env*`, the three unreleased example records' pages, and the dated files that name private
correspondence (`dossier/standards_mapping_2026-12-10.md`, `dossier/authority_links_2026-12-10.json`,
`dossier/owner_check_packet_2026-12-10.md`).

## Security step on the same day

The Gemini API key shown in the screenshot committed to the private history (688934d) was **deleted** in Google AI Studio on 2026-12-20
(key list empty afterwards). Its usage page showed 242 requests, all on 2026-12-10, and none after. No replacement key was created;
the v0.2 cross-family check will need a new one. The private history was not rewritten: the key in it no longer works.

## How to update the public site

1. Change records or tools here, as usual (claims are never edited in place).
2. `python -B -I dossier/tools/make_public_repo.py public-repo` (refuses on any leak-scan hit).
3. Commit and push in `public-repo/` (the local checkout of the public repository, gitignored here). The workflow checks, builds and deploys; a failed check deploys nothing.

The model-check scripts now read `ANTHROPIC_API_KEY` from the environment or from the env file named by `CWL_ENV_FILE`
(the earlier runs used a sibling project's `.env`; set `CWL_ENV_FILE` to it to re-run them).
