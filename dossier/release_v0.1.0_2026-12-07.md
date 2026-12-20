# Release v0.1.0 (2026-12-07)

Dated record of the first public deposit. Not updated afterwards.

| Item | Value |
|---|---|
| Record | https://zenodo.org/records/24916323 |
| DOI (this version) | 10.5281/zenodo.24916323 |
| Concept DOI (all versions) | 10.5281/zenodo.24916322 |
| Title | Cultural Worldbuilding Lab: Jeongjo-era demo dossier |
| Creator | Yi, Jisoo (ORCID 0009-0008-1426-605X), no affiliation |
| File | `cultural-worldbuilding-lab-dossier-v0.1.0.zip`, 99,634 bytes, md5 `8221c2bc52ff2a95b29dfc1cda87bafe` (the same as the zip uploaded; read back from Zenodo's public API) |
| Contents | 8 records, 12 sources, the schemas and validator, `MANIFEST.sha256`, `CITATION.cff`, `.zenodo.json`, `README.md`, `DEPOSIT_STATUS.md` (all gates passed) |
| Zenodo licence field | CC0 1.0 (`cc-zero`). The bundle README states the split decided in C6: CC0 for facts and metadata, CC BY 4.0 for the project's own prose |
| Access | Open |
| Published | 2026-12-07, by the owner's instruction, through the Zenodo web interface (a draft was created by `dossier/tools/upload_zenodo.py`, which never publishes) |

## How it was reviewed (as the deposit README states)

All 8 records are `human_reviewed`. Four were reviewed with the owner claim by claim in a chat walk-through (`cwl-evt-nangnamheon-yangnoyeon`,
`cwl-con-geojunggi`, `cwl-con-cheonse-manse`, `cwl-con-hung-seungha`). Four were approved on Claude's recommendations at the owner's
instruction (`cwl-grp-jangyongyeong`, `cwl-evt-bongsudang-jinchan`, `cwl-con-myeollyugwan`, `cwl-evt-hwaseong-seongyeok`). The independent
checks were by AI models of the drafter's family. See `owner_review_log_2026-12.md`.

## Known points about this release

- The Zenodo licence field cannot express the CC0 / CC BY split; the README does. The Zenodo metadata can be edited after publication; the file cannot.
- The "I already have a DOI" form default had to be switched to "No, I need one" before publishing; the DOI was minted on publish.
- Kim 2009's three cost figures differ by 18냥; the record quotes them as printed (hwaseong-seongyeok c015).

## Access tokens

Two personal access tokens existed on the Zenodo account: the original (truncated when copied into `.env`, so unusable) and a second with only
`deposit:write`. The second one's value was visible in a browser screenshot during this session. **Both were deleted on 2026-12-07 after publishing**;
the account has no tokens now. `.env` holds an empty `ZENODO_TOKEN=`. A new version needs a new token.

## Records after the release

`release.release_doi` on the 8 deposited records now holds the version DOI. The deposited copy of each record has `null` there: a release cannot
contain its own DOI. A later version will carry this DOI.
