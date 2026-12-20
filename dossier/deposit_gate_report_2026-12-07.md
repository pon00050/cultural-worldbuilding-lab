# Deposit gate report (2026-12-07)

Dated record of one build. Not updated afterwards. Produced by running `dossier/tools/build_deposit.py` in draft mode, then
`--final` to confirm what it refuses on. The draft bundle was written to the session scratchpad and nothing was uploaded.
The bundle's `README.md`, `CITATION.cff`, `.zenodo.json` and `DEPOSIT_STATUS.md` were read in full.

## Gates (from `DEPOSIT_STATUS.md`)

| Gate | State | Who clears it |
|---|---|---|
| Owner review of every record (P2) | **OPEN**: 0 of 8 records `human_reviewed` | **Owner.** Use `dossier/review_packet_2026-12-07.md` |
| Output licences decided (C6) | pass | Decided 2026-12-07 (CC0 facts, CC BY 4.0 prose) |
| Validator clean | pass: 0 errors, 2 warnings in the 8 deposited records (`GANJI_UNCHECKED`: the day 干支 comes from KASI, not the source text) | Claude |
| Rights read at source for every quoted layer | pass: 0 open items | Claude, 2026-12-05 and 2026-12-07 |
| Creator name and ORCID | pass: `Yi, Jisoo`, `0009-0008-1426-605X` | Owner, checked against the public ORCID record |

`build_deposit.py --final` **refuses on exactly one gate**, the owner review: "0 of 8 records human_reviewed".

## What the draft bundle contains (read, not just counted)

- Eight records and the 11 sources they cite, each source with its rights per layer; the validator schemas; a checksum
  manifest.
- The 실록 credit line in the KOGL Type 1 form the owner accepted. A statement that no 국역 and no image is included.
- `CITATION.cff` and `.zenodo.json` carry the creator and the CC0 licence. No affiliation is written (owner: optional).
- The bundle README states that every claim was drafted by AI models (named), that review state is per record, and that
  corrections are new claims that supersede old ones.

## Not gated by the script, but needed before a DOI

| Item | Who | Note |
|---|---|---|
| Zenodo account and access token | Owner | The token goes in `.env`, not in chat. A manual upload of the bundle works without one |
| Go-ahead to mint the DOI | Owner | Outward-facing and permanent, so Claude asks once right before it |
| Public GitHub repo | Not needed | The DOI does not need a public repo. If the owner wants one, run the leak audit first (the origin conversation is protected only by `.gitignore`) |
| Review of the bundle's `README.md` wording | Owner | It is generated; read it once |

## One caution for the review

The owner's read is the only human check. The independent checker is a model from the drafter's family. In this run the
claims that the checker did not mark "supported" are listed per record in the review packet.
