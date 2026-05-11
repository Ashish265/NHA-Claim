# Delta Report: `nha_ps1_skeletal_notebook_main_0.73.ipynb` vs `nha_ps1_skeletal_notebook_main.ipynb`

## Executive Summary

Both notebooks implement the same overall PS1 pipeline architecture (ingest -> OCR -> classify -> row mapping -> timeline -> rules -> export).  
The newer `nha_ps1_skeletal_notebook_main.ipynb` introduces targeted robustness improvements, mainly in:

- date extraction/normalization coverage,
- filename-assisted inference (for doc type and dates),
- package-specific field extraction richness,
- fallback logic to reduce false `extra_document`,
- stricter safeguards for missing mandatory date anchors.

Most of the large raw diff size is from notebook JSON/cell structure and outputs, not from a complete rewrite of logic.

---

## 1) Date Handling: Major Practical Upgrade

### What changed

Compared to `0.73`, the new notebook adds:

- `extract_compact_calendar_dates(text)`
- `augment_dates_with_filename(file_name, dates)`
- `enforce_minimum_date_fields(package_code, rows)`

and expands `DATE_PATTERNS` to include additional formats such as:

- `YYYY-MM-DD` style variants,
- dotted full-year dates,
- ordinal textual dates like `5th March 2026`.

### Behavioral impact

- In `0.73`, date extraction relies mostly on OCR text and fewer patterns.
- In the new notebook, dates can be recovered from filenames and compact digit patterns too.
- For `MG006A`/`SB039A`, missing date anchors are now auto-filled more aggressively at case level (`pre_date/post_date`, `doa/dod`), reducing null fields.

This directly improves schema completeness and lowers rule failures caused by missing dates.

---

## 2) Row Mapping Heuristics: Expanded Clinical Signal Coverage

### What changed

`populate_row_for_package()` in the new notebook significantly broadens keyword coverage.

Examples:

- `MG064A`: more anemia/severity synonyms and Hb threshold handling (`hb < 7`, variants, numeric extraction).
- `SG039C`: richer symptom/procedure vocabulary (`biliary`, `ruq pain`, etc.).
- `MG006A`: broader fever/symptom lexicon.
- `SB039A`: more arthritis variants and implant evidence terms.

Also, date assignment logic in new version is less restrictive for some package paths (uses extracted dates more readily, then backfills/normalizes).

### Behavioral impact

- Better recall on noisy real-world file names and OCR text.
- Fewer false negatives in package-specific rule fields.
- More consistent downstream decisioning confidence.

---

## 3) Document Type Recovery: Filename-Assisted Fallback

### What changed

The new notebook introduces filename-driven signals and override logic in the processing flow:

- filename signal mapping (`FILENAME_SIGNALS` / helper for filename doc-type inference),
- override in `process_case()` when text classification is weak or returns `extra_document`.

### Behavioral impact

- In low-OCR or noisy-image scenarios, filename priors now rescue classification.
- Reduces over-flagging as `extra_document`.
- Improves document-rank assignment and mandatory-doc detection indirectly.

---

## 4) Process Pipeline Sequence: Additional Post-Processing Step

### What changed

In `process_case()`:

- `0.73`: backfill dates -> normalize dates.
- New: backfill dates -> normalize dates -> **enforce minimum date fields**.

The newer flow also includes filename-based doc-type correction before row finalization.

### Behavioral impact

- Stronger guarantees on mandatory date fields for evaluator-required schemas.
- More stable case-level outputs across mixed document quality.

---

## 5) Timeline/Rules Core: Mostly Stable

### What stayed largely the same

Core logic in these components is structurally similar between both versions:

- `build_episode_timeline()`
- `aggregate_case_rows()`
- `run_rules_engine()`
- `export_case_outputs()` / `export_batch_outputs()`
- `validate_output_rows()` / `validate_batch_outputs()`

### Minor practical differences

- The new version benefits from richer upstream extraction, so timeline and rule outcomes can differ even if these components are similar.

---

## 6) Non-Implementation Noise in Diff (Important)

Large portions of raw notebook diff are due to:

- cell JSON ordering/serialization differences,
- execution counts,
- printed outputs/tables from different runs/environments.

These should not be interpreted as architecture rewrites.

---

## Net Effect on Quality

The new `nha_ps1_skeletal_notebook_main.ipynb` is a **robustness-focused evolution** of `0.73`, not a redesign.

Expected practical improvements:

- higher schema completeness,
- fewer missing mandatory dates,
- fewer false `extra_document` classifications,
- better tolerance to OCR failure/noisy scans/filename-heavy clues,
- more stable adjudication outputs across real submissions.

---

## Quick “What actually changed most” list

If you only track five deltas, track these:

1. Added filename-derived date extraction and merging.
2. Added `enforce_minimum_date_fields(...)` safeguard.
3. Added filename-assisted doc-type override in `process_case(...)`.
4. Expanded package-specific keyword heuristics in row mapping.
5. Expanded date regex coverage and stricter normalization pathway.

