# README for `nha_ps1_skeletal_notebook_main.ipynb`

## Purpose

This notebook is the starter scaffold for **NHA Hackathon - Problem Statement 01**:
- Clinical document classification
- STG/policy compliance checks
- Explainable claim decisioning
- Episode timeline construction

It is designed to produce:
- Strict per-page/per-package JSON rows (expected PS1 evaluator format)
- Human-readable summary output
- Episode timeline output
- Final claim decision: `PASS`, `CONDITIONAL`, or `FAIL`

## Notebook file

- `nha_ps1_skeletal_notebook_main.ipynb`

## Dataset

- Databank ID: `c110a5f8-6e79-43bd-bd7a-979677354958`
- Package codes used:
  - `MG064A`
  - `SG039C`
  - `MG006A`
  - `SB039A`

The notebook auto-checks multiple candidate paths for claims data (including local and sandbox paths), and prints the resolved `DATA_ROOT`.

## Environment and dependencies

Typical dependencies used in the notebook:
- `pandas`
- `numpy`
- `Pillow`

Optional/conditional in some environments:
- `databank_download_widget`
- `nha_client`
- `pytesseract`
- `PyMuPDF` (`fitz`)
- `opencv-python` (used when available for blur/edge features)

Install basics locally if needed:

```bash
pip install pandas numpy pillow
```

For closer parity with notebook behavior:

```bash
pip install pymupdf pytesseract opencv-python
```

## How to run

1. Open `nha_ps1_skeletal_notebook_main.ipynb`.
2. Run cells in order, top to bottom.
3. In the dataset section:
   - If data is already available, continue.
   - Otherwise use the download widget with the databank ID.
4. Confirm printed config values:
   - `DATA_ROOT`
   - `OUTPUT_ROOT`
5. Run the remaining pipeline cells to generate adjudication outputs.

## Core implementation flow

The notebook runs this sequence:

1. Discover case files and infer package code (`discover_cases`).
2. Convert files into page payloads (`extract_pages`).
3. OCR per page with fallback chain (`run_ocr`).
4. Estimate quality + detect visual cues (`estimate_page_quality`, `detect_visual_elements`).
5. Classify document type (`classify_document_type`), with filename-based recovery when text confidence is weak.
6. Map page evidence to strict package schema rows (`populate_row_for_package`).
7. Normalize/backfill dates (`backfill_case_dates`, `normalize_dates_in_rows`, `enforce_minimum_date_fields`).
8. Build timeline (`build_episode_timeline`) and run rules (`run_rules_engine`).
9. Export strict + human-readable outputs (`export_batch_outputs`).

## Output location

The notebook writes outputs under:
- Local runs: `./output` (or the configured output path)
- Evaluator/sandbox contexts: `/mnt/databanks/output` when applicable

PS1 package aggregate artifacts are generated for available packages, typically including:
- `MG006A.json`
- `MG064A.json`
- `SG039C.json`
- `SB039A.json`

Additional artifacts include:
- `package_csv/<PACKAGE>.csv`
- `claim_decisions.csv`
- `timeline_summary.csv`
- per-case outputs under `per_page_json/`, `human_readable/`, `timelines/`, and `decisions/`

## Notes

- The notebook is a scaffold and is meant to be adapted.
- If the widget is unavailable, provide the dataset manually in one of the expected `Claims` paths.
- If execution fails due to missing packages, install dependencies and re-run from the top to rebuild state.
- Output schema order is strict; the notebook includes validation helpers to verify this before submission.
