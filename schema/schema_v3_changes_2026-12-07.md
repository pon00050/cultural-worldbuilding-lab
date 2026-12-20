# Schema changes for Q3 and Q4 (2026-12-07)

Dated record of one change set. Not updated afterwards. Both changes were decided by the owner on 2026-12-07 and each
ships with its validator rule and controls (README rule for `schema/`). The schema file keeps its name
(`record_schema_v2.json`); the "v3" in this file's name only marks the change set.

## Q3: the 실록 locator accepts undated 五禮 序例 article ids

- **Problem:** `wda_20002016_001` (세종실록 128권, 五禮 吉禮序例 冠冕圖 殿下冕服) was rejected, so the most direct source
  for the 9류 crown could not be cited.
- **Observed on the page** (https://sillok.history.go.kr/id/wda_20002016_001, read 2026-12-07 [V]): the original text
  has 「殿下冕服 【依永樂元年賜與之制。】 玉圭。冕五色珠九旒, 【旒各九玉。】」. The page has no regnal date, only the
  path 五禮 / 吉禮序例 / 冠冕圖 / 殿下冕服.
- **Change:**
  - `record_schema_v2.json`, citation rule for `locator_type: sillok_article_id`: the pattern now accepts either the
    dated form (`1` + year + month + leap + day) or `2` followed by seven digits.
  - `validate.py`: new `SILLOK_ID_UNDATED`. Accepted as a citation locator. **Never accepted as a date anchor**:
    using it as `date_original.sillok_article_id` raises `SILLOK_ID_DATE`, because its digits are not a date.
  - The dated-id pattern for `date_original.sillok_article_id` is unchanged.
- **Limit [H]:** the undated form was seen in one article. The pattern generalises from that sample. If another
  undated article id fails the pattern, widen it again with its own control.
- **Controls added:** reject a locator with a leading 3 (`wda_30002016_001`); reject an undated id as a date anchor;
  accept the undated id as a citation locator.

## Q4: a `controlled` flag for a measured absence

- **Problem:** grades A–C need a supporting citation, so a measured absence cannot rise above D, and nothing told a
  reviewer that an absence was measured with controls rather than guessed.
- **Change:**
  - `attestation.controlled` (boolean, optional) in `record_schema_v2.json`.
  - `validate.py`: when `controlled` is true the claim must be **grade D** (`CONTROLLED_GRADE`) and the attestation
    status must be `not_attested_in_searched_corpus` (`CONTROLLED_STATUS`). The existing `NEG_ATTEST` rules already
    require, for every logged search, a known-answer control that hit and a nonsense control that returned nothing.
- **Difference from the plan:** the plan said the flag should require both controls to be described in the claim's
  reasoning. That would be a prose check. The controls are already required as structured fields in each search-log
  entry, so the validator checks those instead. This is a stronger, derived test.
- **Existing claims:** negative claims written before today carry no flag. Claims are never edited in place, so they
  stay as they are. A superseding claim would be the route if the owner wants the flag on one. The flag can also be
  derived: a D-grade claim with status `not_attested_in_searched_corpus` whose logs pass the `NEG_ATTEST` rules is a
  controlled negative whether or not it is flagged.
- **Controls added:** reject the flag on a grade C claim; reject it on an `attested` claim; accept a grade D
  negative with passing controls and the flag set.

## Result

Validator: 0 errors on all current records. Negative controls: 32 of 32 rejected for the expected reason, positive
controls 6 of 6 accepted, 0 wrong. (Before: 28 and 4.)

A first run of the new positive fixture was rejected because grade D requires `reasoning`; the fixture was fixed, not
the rule.
