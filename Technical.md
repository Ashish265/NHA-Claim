# Technical Architecture - NHA PS1 Auto-Adjudication

This document describes the **reference implementation** in [`nha_ps1_skeletal_notebook_main.ipynb`](nha_ps1_skeletal_notebook_main.ipynb). That notebook is an **official hackathon starter scaffold** (participants may extend or replace logic while keeping evaluator contracts).

## Objective

Build an explainable auto-adjudication pipeline for PS1 that:
- ingests mixed healthcare documents per claim,
- classifies and extracts evidence,
- validates compliance against STG-like rules,
- and outputs `PASS`, `CONDITIONAL`, or `FAIL` with traceable reasons.

## Solution Topology

```mermaid
flowchart LR
    A[Input Claims Dataset<br/>Package folders + case files] --> B[Notebook Orchestrator<br/>nha_ps1_skeletal_notebook_main.ipynb]
    B --> C[Preprocessing Layer<br/>file discovery, type detection, page normalization]
    C --> D[Document Intelligence Layer<br/>OCR + layout + visual cue signals]
    D --> E[Clinical Evidence Layer<br/>doc classification, entity extraction, timeline events]
    E --> F[Rule Engine<br/>STG/policy checks, mandatory/extra docs, confidence scoring]
    F --> G[Decision Engine<br/>PASS / CONDITIONAL / FAIL]
    G --> H[Output Builder<br/>package JSON, summaries, timelines, CSV]
    H --> I[Output Storage<br/>local output/ or /mnt/databanks/output]

    J[(Optional NHAclient)] -. model reasoning .-> D
    J -. enriched extraction .-> E
```

## Component Notes

- **Input Layer**: Reads package-wise claims (`MG064A`, `SG039C`, `MG006A`, `SB039A`) from resolved data roots.
- **Preprocessing**: Handles supported formats (`pdf`, `png`, `jpg`, `tif`, `bmp`), page/image normalization, and metadata capture.
- **Document Intelligence**: Uses an explicit OCR fallback chain (`pytesseract` → optional NHA image model → filename text fallback), then combines text cues, visual tags, and package-aware classification (optional **`model_classify_document_page`** VLM path when `NHAclient` is configured).
- **Evidence Layer**: Maps extracted findings to package-specific clinical requirements and timeline milestones.
- **Rule Engine**: Evaluates mandatory evidence, visual requirements, timeline consistency, and policy constraints to compute compliance outcomes.
- **Decision Engine**: Converts rule outcomes into final adjudication class with confidence and rationale.
- **Output Builder**: Produces strict schema JSON/CSV artifacts plus human-readable summaries/timelines for auditability.

## User Journey (Step by Step)

1. User opens `nha_ps1_skeletal_notebook_main.ipynb`.
2. User runs setup/import cells (Tesseract path probing; on POSIX, optional `/mnt/databanks/output/.participant_ready` for evaluator probes).
3. If `Claims/` is not found under known roots, user runs the databank cell: **PS1 Databank ID** `c110a5f8-6e79-43bd-bd7a-979677354958` (widget from `databank_download_widget`), or places data manually under a candidate path.
4. User runs the **CONFIG** cell: `resolve_data_root()` scans `DATA_ROOT_CANDIDATES` (e.g. `./Claims`, `./<DATABANK_ID>/Claims`, repo `data/<DATABANK_ID>/Claims`); `resolve_output_root()` chooses `/mnt/databanks/output`, `PARTICIPANT_OUTPUT_DIR`, or local `notebook/output` / `output` next to the project.
5. Optional: set `NHA_CLIENT_ID` and `NHA_CLIENT_SECRET` for live `NHAclient` text/vision calls (`USE_MODEL_DOCUMENT_CLASSIFICATION`, `model_classify_document_page`).
6. User runs pipeline cells to scan claims and enumerate files package-wise.
7. System preprocesses each file/page and prepares analysis inputs.
8. System classifies document types and extracts clinical/administrative evidence.
9. System constructs episode timeline events (admission → investigation → procedure → discharge).
10. Rule engine validates STG/policy expectations and flags missing/inconsistent evidence.
11. Decision engine assigns `PASS`, `CONDITIONAL`, or `FAIL` with reasons.
12. Output module writes artifacts under `OUTPUT_ROOT` (see **Output layout** below), including grader-facing `{package}.json` files for each of `PACKAGE_CODES`.
13. User may run `validate_batch_outputs` / `run_smoke_validation` and `pre_submit_hard_stops` before submission; reviews `render_decision_report` and iterates.

## Output layout (as implemented in the notebook)

Under `OUTPUT_ROOT`:

- `per_page_json/<package>/<case_id>.json` — strict rows plus optional `_classification_audit` per page
- `package_csv/<package>_<case_id>.csv` and rolled-up `package_csv/<package>.csv`
- `human_readable/<package>/<case_id>.html`
- `timelines/<package>/<case_id>.csv` and batch `timeline_summary.csv`
- `decisions/<package>/<case_id>.json` and batch `claim_decisions.csv`
- **`MG064A.json`**, **`SG039C.json`**, **`MG006A.json`**, **`SB039A.json`** — one JSON list per package (empty list if no rows), filenames expected by the grader

## User Journey Sequence

```mermaid
sequenceDiagram
    participant U as User
    participant N as Notebook
    participant D as Dataset Source
    participant R as Rule Engine
    participant O as Output Store

    U->>N: Open notebook and run setup
    U->>N: Start dataset step
    alt Dataset already present
        N->>N: Resolve existing Claims path
    else Download required
        N->>D: Invoke databank download widget
        D-->>N: Provide Claims dataset
    end
    U->>N: Run end-to-end pipeline cells
    N->>N: Preprocess + OCR + classify + extract evidence
    N->>R: Submit timeline + evidence + package context
    R-->>N: Compliance results + rule reasons
    N->>O: Write JSON/CSV/summary outputs
    N-->>U: Show PASS/CONDITIONAL/FAIL with explanation
```

## Traceability and Explainability

- Every decision should be linked to extracted evidence and rule checks.
- Timeline output helps reviewers validate clinical event order and consistency.
- Summary outputs provide human-readable rationale for audit and appeals workflows.

## What This Notebook Does

This notebook takes claim files (`PDF`/images), processes them page-by-page, and produces:

- package-specific strict JSON rows (evaluator format),
- human-readable summary tables,
- case timeline,
- final decision (`PASS` / `CONDITIONAL` / `FAIL`) with reasons.

The target packages are `MG064A`, `SG039C`, `MG006A`, and `SB039A`.

## Pipeline Flow (Mental Model)

The core flow is:

1. Discover cases/files from `Claims/` using `discover_cases()` and infer package code.
2. Split files into pages with `extract_pages()` (`fitz` for PDF, PIL for images).
3. OCR each page via `run_ocr()`:
   - tries `pytesseract`,
   - falls back to NHA image model (if credentials/client available),
   - final fallback: filename-derived text.
4. Quality + visual cues:
   - `estimate_page_quality()` (contrast/blur/text density/small page),
   - `detect_visual_elements()` (stamp/signature/qr/implant/photo heuristics).
5. Document classification: optional **VLM** path via `model_classify_document_page` (package-specific disambiguation prompts); otherwise package-aware keyword + filename fusion in `classify_document_type()` (with thresholds like `MODEL_DOC_CONFIDENT_THRESHOLD`, filename override guards for risky types).
6. Map each page to exact output schema row in `populate_row_for_package()`; `infer_document_rank()` and `reconcile_case_ranks()` stabilize ordering; `KEY_ALIASES` normalizes organizer key names (e.g. `S3_link/DocumentName` → `link`).
7. Date cleanup/backfill (`normalize_date`, `normalize_dates_in_rows`, `backfill_case_dates`, `enforce_minimum_date_fields`) with notebook constants such as `VALID_YEAR_MIN` / `VALID_YEAR_MAX`, `SB039A_MIN_ADMISSION_YEAR`.
8. Build timeline via `build_episode_timeline()`.
9. Run rules engine via `run_rules_engine()` → `ClaimDecision` (`PASS` / `CONDITIONAL` / `FAIL`); visual-policy messages are combined into `rule_flags` in the returned dataclass instance.
10. Export case/batch outputs through `export_case_outputs()` / `export_batch_outputs()`.

The two top-level runners are:

- `process_case(..., max_files=...)` for one case,
- `run_batch(..., max_cases_per_package=..., max_files_per_case=...)` for many cases (`RUN_FULL_DATASET` vs `SMOKE_*` limits for quick runs).

## Key Design Details

- **Strict schema control**: `PACKAGE_SCHEMAS` defines exact field order for each package.
- **Extra document logic**: pages not fitting package-required doc types are flagged `extra_document`.
- **Document ranking**: `infer_document_rank()` assigns timeline-ish rank per package (`99` for extra docs).
- **Graceful degradation**: works without NHA credentials; model calls are optional.
- **Validation helper**: `validate_output_rows()` checks exact key order/name compliance.
- **Date robustness**: filename-assisted date extraction + case-level backfill + minimum date enforcement reduce null anchors for `MG006A` and `SB039A`.
- **Classification robustness**: weak text classification can be corrected using filename signals to reduce false `extra_document`; optional vision model classification with audit trail in `PageResult.classification_audit` (exported as `_classification_audit` on per-page JSON).
- **Pre-submit checks**: `validate_output_rows` (exact key order vs `PACKAGE_SCHEMAS`), `summarize_case_distribution`, `pre_submit_hard_stops` (e.g. clinical-notes share floor, rank-99 ceiling), `validate_batch_outputs`, `run_smoke_validation`.
- **Examples**: `load_example_jsons()` optionally loads organizer sample JSON (`MG064A_Anemia.json`, etc.) for schema spot-checks — not required for the main dataset path.