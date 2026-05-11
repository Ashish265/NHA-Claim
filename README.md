# NHA PS1 Auto-Adjudication

Explainable auto-adjudication for **NHA Hackathon Problem Statement 01**: mixed healthcare documents per claim, document classification, STG-style rule checks, and claim decisions (`PASS` / `CONDITIONAL` / `FAIL`) with auditable outputs.

## Primary artifact

| Item | Location |
|------|----------|
| Main notebook | [`nha_ps1_skeletal_notebook_main.ipynb`](nha_ps1_skeletal_notebook_main.ipynb) |
| Copy under `notebook/` | [`notebook/nha_ps1_skeletal_notebook_main.ipynb`](notebook/nha_ps1_skeletal_notebook_main.ipynb) |

The notebook is a **starter scaffold** you can extend; keep evaluator-facing output contracts stable.

## Documentation

| Document | Purpose |
|----------|---------|
| [`Technical.md`](Technical.md) | High-level architecture, user journey, pipeline mental model, output layout |
| [`Technical architecture.md`](Technical architecture.md) | Block-by-block deep dive and data contracts |
| [`Evaluation criteria guide.md`](Evaluation criteria guide.md) | How to score and review submissions |
| [`notebook/README.md`](notebook/README.md) | Notebook-focused notes (dataset paths, packages, tips) |

## Quick start

1. Install Python dependencies used in the notebook (see import cell; examples include PyMuPDF, Pillow, pandas, pytesseract, etc.).
2. Install [Tesseract OCR](https://github.com/tesseract-ocr/tesseract) and ensure it is on `PATH` (the notebook probes common install locations on Windows and Linux).
3. Open the main `.ipynb` and run cells top to bottom.
4. **Dataset:** PS1 databank ID `c110a5f8-6e79-43bd-bd7a-979677354958`. Use the platform databank widget when data is missing, or place `Claims/` under a path the notebook already probes (e.g. `./Claims`, `./<DATABANK_ID>/Claims`, `data/<DATABANK_ID>/Claims`).
5. **Optional models:** set `NHA_CLIENT_ID` and `NHA_CLIENT_SECRET` for live `NHAclient` text/vision calls (document classification and OCR fallback).

Outputs resolve to `/mnt/databanks/output` in evaluator-style environments, or to a local `output/` folder (see `resolve_output_root()` in the notebook). Grader-facing package files include **`MG064A.json`**, **`SG039C.json`**, **`MG006A.json`**, and **`SB039A.json`** (each a JSON array).

## Packages

`MG064A`, `SG039C`, `MG006A`, `SB039A` — see `PACKAGE_SCHEMAS` in the notebook for exact per-row key order.

## Optional UI

The [`UI/`](UI/) directory contains a separate application (see [`UI/README.md`](UI/README.md)) and is not required to run the PS1 notebook pipeline.
