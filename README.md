# Cultural Worldbuilding Lab: source-cited records on Jeongjo-era Korea

**Site:** https://pon00050.github.io/cultural-worldbuilding-lab/ · **Citable release:** v0.1.0,
[10.5281/zenodo.24916323](https://doi.org/10.5281/zenodo.24916323) · **Author:** Yi, Jisoo (이지수),
ORCID [0009-0008-1426-605X](https://orcid.org/0009-0008-1426-605X)

Claim-level records on the 1795 Hwaseong events and three disputed points of historical accuracy (冕旒冠 9류/12류,
千歲/萬歲, 薨/昇遐 by period), for people who write, film, design or teach about Jeongjo-era Korea. Every claim carries the
조선왕조실록 article or source it rests on, a verbatim support span, its period, an evidence grade and its review state.

**What this is not:** expert-reviewed. AI models drafted every claim; a second model of the same family and a model of
another family checked them against their sources; the owner reviewed each record (four claim by claim, four on the
drafter's recommendation). How each step was done is on the site's [disclosure page](https://pon00050.github.io/cultural-worldbuilding-lab/disclosure.html).

## What is here

| Path | What it is |
|---|---|
| `dossier/records/` | The records, one JSON file per record (schema v2). The 8 records in release v0.1.0 are the ones the site shows |
| `schema/` | Record and source schemas, the validator (`validate.py`), its negative controls, the source registry and example records (drafts, not reviewed) |
| `dossier/verification/` | The independent claim checks: per-item verdicts, the planted-error key, the cross-family (Gemini) run and their reports |
| `dossier/tools/` | Every script that built, checked, corrected and published the records, including `build_site.py` (the site) |
| `dossier/*.md` | Dated run records: how the dossier was built, reviewed, corrected and released |

Corrections are never made by editing a claim: a new claim supersedes the old one, and both stay in the file. The site's
[corrections page](https://pon00050.github.io/cultural-worldbuilding-lab/corrections.html) lists them.

## Check it yourself

```
pip install jsonschema
python -B schema/validate.py dossier/records/*/*.json     # every record against its schema and cross-field rules
python -B schema/negative_controls_v2.py                  # broken records must be rejected for the right reason
python -B dossier/tools/build_site.py _site --released-only
```

To check one claim by hand: open its record, read `citations[].locator` (for example `wva_11902113_001`), open
`https://sillok.history.go.kr/id/<locator>` and find the `quote_original` text in the 원문.

Re-running the claim checks (`verify_claims.py`, `verify_claims_gemini.py`) needs the 실록 bulk text from data.go.kr
(dataset 15053647, KOGL Type 1) passed by path and your own API keys; the 국역 cache they read is not included. Some
tools (the deposit builder and review packets) read the private working repository's status script and will not run here.
**The planted-error key is public**, so that test set can no longer be used blind.

## How the site is published

`.github/workflows/site.yml` runs on every push: leak scan (with its controls), the validator, the negative controls,
then `build_site.py`, then GitHub Pages. Nothing deploys unless every check passes. The working copy of this project is
private (it holds correspondence and notes that are not for publication); this repository is copied from it by a script
and checked before each push.

## Licences

Facts and metadata CC0 1.0; the project's own prose CC BY 4.0; code MIT. Third-party quotations keep their own terms:
see `LICENSE-DATA.md`.

## Errors

Please open an issue. Say which record and claim id, and what the source says.
