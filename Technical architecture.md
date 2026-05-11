# Technical Architecture Deep Dive - NHA PS1 Auto-Adjudication

This deep dive tracks the current behavior of [`nha_ps1_skeletal_notebook_main.ipynb`](nha_ps1_skeletal_notebook_main.ipynb) (starter scaffold; paths, toggles, and filenames below reflect that notebook).

## 1) Architecture Intent

The solution is designed as a notebook-driven pipeline that can run in both:
- **NHA sandbox/evaluator runtime** (databank download widget, `/mnt/databanks/output`, optional `nha_client.NHAclient` when `NHA_CLIENT_ID` / `NHA_CLIENT_SECRET` are set), and
- **local development runtime** (local `Claims` / `data/<DATABANK_ID>/Claims`, output under `notebook/output` or project `output` when the evaluator mount is absent).

Core architecture goals:
- Handle noisy, mixed-format claim documents at scale.
- Produce deterministic, schema-compliant outputs for evaluation.
- Keep decisions explainable through evidence and rule-level reasons.
- Support iterative refinement without changing the high-level pipeline contract.

---

## 2) End-to-End Block Topology

```mermaid
flowchart TD
    A[Claims Input Resolver] --> B[File Discovery and Inventory]
    B --> C[Preprocessing and Page Normalization]
    C --> D[Document Intelligence]
    D --> E[Evidence Structuring]
    E --> F[Timeline Construction]
    F --> G[STG/Policy Rule Engine]
    G --> H[Decision Engine]
    H --> I[Output Assembly]
    I --> J[Persistence and Review]

    K[(Optional NHAclient)] -. assists .-> D
    K -. enriches extraction .-> E
```

---

## 3) Deep Dive by Block (Current Implementation)

## A. Claims Input Resolver

**Responsibility**
- Detect where the dataset exists by checking multiple candidate roots.
- Validate that package folders contain actual claim data.

**Inputs**
- Candidate root paths (sandbox paths + local paths).
- Expected package list (`MG064A`, `SG039C`, `MG006A`, `SB039A`).

**Processing**
- Path probing via `DATA_ROOT_CANDIDATES`: e.g. `CURRENT_DIR/Claims`, `CURRENT_DIR/<DATABANK_ID>/Claims`, `PROJECT_ROOT/data/<DATABANK_ID>/Claims` (PS1 databank UUID `c110a5f8-6e79-43bd-bd7a-979677354958`).
- `claims_root_has_data()` requires at least one `PACKAGE_CODES` folder with contents.
- Early notebook cell may create `/mnt/databanks/output/.participant_ready` on POSIX for platform probes.
- `resolve_output_root()` order: `PARTICIPANT_OUTPUT_DIR` if set; else evaluator mount when Argo-like env, cwd under `/mnt/`, or `/mnt/databanks` exists; else existing `/mnt/databanks/output`; else **`NOTEBOOK_DIR/output`** (typically `notebook/output` in-repo).

**Outputs**
- Resolved `DATA_ROOT`.
- Resolved `OUTPUT_ROOT`.
- Readiness signal for downstream blocks.

**Why this block matters**
- Removes environment coupling and avoids hardcoded paths.
- Enables one notebook to run in evaluator and local contexts.

---

## B. File Discovery and Inventory

**Responsibility**
- Traverse package/case folders and build the processing queue.
- Filter only supported document formats.

**Inputs**
- `DATA_ROOT`
- Supported extensions list (e.g., `pdf`, `png`, `jpg`, `tif`, `bmp`).

**Processing**
- Recursive file listing under package claim folders.
- Per-claim/per-package indexing.
- Basic metadata capture (file name, extension, path, package code, case id).
- Defensive package inference from:
  - folder hierarchy,
  - filename segments,
  - optional lookup map.

**Outputs**
- Canonical inventory table of files/pages to process.
- `CASE_PACKAGE_LOOKUP` for downstream package-aware logic.

**Why this block matters**
- Establishes deterministic processing order and reproducibility.
- Prevents unsupported files from polluting downstream logic.

---

## C. Preprocessing and Page Normalization

**Responsibility**
- Convert heterogeneous inputs into analysis-ready page units.

**Inputs**
- Raw files from inventory.

**Processing**
- PDF page extraction or raster handling.
- Orientation/size normalization for image pages.
- Lightweight quality safeguards for low-resolution or skewed scans.
- Deterministic page payload creation with:
  - `file_name`,
  - `file_path`,
  - `page_number`,
  - `text_hint` (filename-derived fallback cue).

**Outputs**
- Standardized page artifacts (image/text-ready).
- Per-page technical metadata used later for confidence and debugging.

**Why this block matters**
- Better normalization improves OCR/classification reliability.
- Creates a common interface for downstream intelligence steps.

---

## D. Document Intelligence

**Responsibility**
- Infer document type and relevant signals from each page.

**Inputs**
- Normalized page artifacts.
- Optional model client (`NHAclient`) when credentials/runtime support it.

**Processing**
- OCR/text extraction for semantic clues.
- Layout and visual cue interpretation.
- Filename priors (`_get_filename_doc_scores`, `_get_filename_doc_type`) and keyword heuristics with **stage thresholds** (e.g. `STAGE_A_FILENAME_THRESHOLD`, `HIGH_CONF_CLINICAL_PROTECT`) and **risky-type override floors** (`RISKY_FILENAME_TYPES`, `RISKY_FILENAME_OVERRIDE_MIN`).
- Hybrid decisioning: when `USE_MODEL_DOCUMENT_CLASSIFICATION` is true and credentials exist, **`model_classify_document_page`** calls the NHA vision API with package-specific `_vlm_package_disambiguation` prompts; results are normalized to allowed schema types and compared to keyword fusion via `classify_document_type`.
- OCR fallback chain in `run_ocr`:
  1. `pytesseract`,
  2. optional `call_nha_image_model` on the page image,
  3. filename-derived fallback text.
- `detect_visual_elements` may use page text as an additional cue (function signature includes `extracted_text`).
- Visual detection includes `stamp`, `signature`, `qr_or_barcode`, `implant_sticker`, `photo_evidence` (and heuristics may bias SB039A implant/photo doc types when tags fire).
- `PageResult.classification_audit` records VLM vs keyword paths for exports.

**Outputs**
- Per-page document category predictions with confidence-like indicators and optional `classification_audit` (e.g. `used_vlm`, `vlm_doc_type`).
- Extracted textual snippets/signals for evidence traceability.
- Page-level quality object (`contrast`, `blur_score`, `text_density`, `quality_label`, `poor_quality`).

**Why this block matters**
- This block sets the semantic foundation for compliance checks.
- Hybrid design preserves functionality when platform-only tooling is absent.

---

## E. Evidence Structuring

**Responsibility**
- Transform raw extracted signals into package-aware evidence objects.

**Inputs**
- Classified document signals.
- Package code context and expected clinical artifacts.

**Processing**
- Entity grouping (clinical events, findings, procedures, admin proofs).
- Deduplication and normalization of extracted fields.
- Mapping evidence to requirement buckets (mandatory/supporting/extra).
- Package-specific row shaping via exact schemas (`PACKAGE_SCHEMAS`).
- `populate_row_for_package(...)` derives:
  - required doc presence flags,
  - package-specific clinical signals,
  - date anchors,
  - extra-document tagging,
  - `document_rank`.

**Outputs**
- Structured evidence model per claim/package.
- Gaps and coverage indicators against expected evidence.
- Strict evaluator rows (`strict_rows`) preserving exact key order.

**Why this block matters**
- Bridges raw extraction to rule-evaluable units.
- Enables transparent auditing of “what evidence was found for what rule.”

---

## F. Timeline Construction

**Responsibility**
- Build ordered care-journey events from extracted evidence.

**Inputs**
- Structured evidence with date/time-like references.

**Processing**
- Event detection (admission, investigation, procedure, discharge, etc.).
- Date normalization and conflict resolution (`normalize_date` to `dd-mm-YYYY` with year window `VALID_YEAR_MIN`–`VALID_YEAR_MAX`).
- Ordering and continuity checks.
- Uses normalized dates + **`infer_document_rank` / `reconcile_case_ranks`** to stabilize ordering.
- Flags chronology anomalies (e.g., discharge before admission, out-of-order events).

**Outputs**
- Episode timeline with sequence integrity status.
- Reviewer-friendly timeline table (`timeline_df`).

**Why this block matters**
- Many adjudication checks depend on temporal coherence.
- Timeline also improves explainability for reviewers.

---

## G. STG/Policy Rule Engine

**Responsibility**
- Evaluate claim evidence and timeline against policy logic.

**Inputs**
- Evidence model.
- Timeline model.
- Package-specific rule definitions/expectations.

**Processing**
- Mandatory document checks.
- Consistency checks (cross-document + temporal consistency).
- Missing/extra/non-required document handling.
- Rule-wise scoring/status assignment.
- Visual evidence checks are package-specific (e.g., required photo evidence paths).
- Package-specific clinical checks include fields like anemia severity, fever evidence, implant presence, etc.

**Outputs**
- Rule result set with pass/fail/partial outcomes and reasons.
- `ClaimDecision` dataclass fields: `case_id`, `package_code`, `decision`, `confidence`, `reasons`, `missing_documents`, `rule_flags`, `timeline_flags`.
- **Note:** `run_rules_engine` computes separate `visual_flags` for photo/post-op requirements, but **returns them merged into `rule_flags`** (same list passed to the constructor), so consumers should treat `rule_flags` as including visual-policy messages.

**Why this block matters**
- Encodes policy behavior in an inspectable, composable way.
- Makes failure reasons granular instead of opaque.

---

## H. Decision Engine

**Responsibility**
- Collapse rule outcomes into one adjudication decision.

**Inputs**
- Rule result set + confidence indicators.

**Processing**
- Decision policy mapping:
  - strong compliance -> `PASS`
  - partial evidence/conditional gaps -> `CONDITIONAL`
  - critical policy failures -> `FAIL`
- Reason aggregation and prioritization.
- Confidence is penalty-based from missing docs + rule flags + visual flags + timeline flags.

**Outputs**
- Final decision and concise rationale bundle.

**Why this block matters**
- Produces a simple endpoint classification while preserving explainability.

---

## I. Output Assembly

**Responsibility**
- Build evaluator-compatible and analyst-friendly artifacts.

**Inputs**
- Decision result.
- Rule reasons, evidence links, timeline representation.

**Processing**
- JSON schema shaping for package aggregates.
- CSV/human-readable summary generation.
- Optional formatting harmonization for downstream consumption.
- `export_case_outputs` / `export_batch_outputs` write:
  - `per_page_json/<package>/<case_id>.json` (rows + `_classification_audit` when present),
  - `package_csv/<package>_<case_id>.csv` and `package_csv/<package>.csv`,
  - `human_readable/<package>/<case_id>.html`,
  - `timelines/<package>/<case_id>.csv`,
  - `decisions/<package>/<case_id>.json`,
  - batch: `claim_decisions.csv`, `timeline_summary.csv`,
  - **required grader filenames:** `MG064A.json`, `SG039C.json`, `MG006A.json`, `SB039A.json` (each a JSON list; empty list allowed for packages with no rows).
- `export_batch_outputs` forces `OUTPUT_ROOT` to `/mnt/databanks/output` when `/mnt/databanks` exists (avoids stale kernel paths).

**Outputs**
- Package JSON files (e.g., `MG006A.json`, `MG064A.json`, `SG039C.json`, `SB039A.json` where present).
- Summary/table outputs.
- Timeline representation outputs.

**Why this block matters**
- Ensures outputs are both machine-evaluable and human-auditable.

---

## J. Persistence and Review

**Responsibility**
- Write outputs to configured destination and support reviewer inspection.

**Inputs**
- Final output artifacts.
- `OUTPUT_ROOT` path resolved for environment.

**Processing**
- Persist files under local/evaluator path.
- Expose intermediate and final summaries in notebook cells.

**Outputs**
- Durable output bundle for submission and review loops.

**Why this block matters**
- Completes the operational loop: produce, inspect, refine, re-run.

---

## 4) Data Contracts Between Blocks

Key contracts that keep the pipeline stable:
- **Inventory Contract**: each item has package, case, file identity, and extension.
- **Page Contract**: each page has normalized representation + provenance metadata (`file_name`, `file_path`, `page_number`, optional image).
- **Evidence Contract**: page-level `PageResult` holds OCR lines, doc type, visual tags, entities, quality, output row, evidence snippet, and `classification_audit`.
- **Row Contract**: `strict_rows` match exact `PACKAGE_SCHEMAS` key order (validator: `validate_output_rows`); organizer key aliases normalized via `KEY_ALIASES` (e.g. `S3_link/DocumentName` → `link`).
- **Rule Contract**: case-level checks emit missing docs, merged rule+visual flags (in `rule_flags` on `ClaimDecision`), timeline flags, and reason text.
- **Decision Contract**: exactly one of `PASS`/`CONDITIONAL`/`FAIL` plus confidence and rationale.
- **QA Contract**: `validate_batch_outputs` combines schema checks with `pre_submit_hard_stops` (e.g. `clinical_notes_share` vs `RANK_COLLAPSE_CLINICAL_NOTES_FLOOR`, `rank99_share` ceiling); `run_smoke_validation` runs a capped `run_batch` for quick checks.

Design guidance:
- Keep contracts additive (append fields, avoid breaking renames).
- Treat rule outputs as immutable inputs to decision aggregation.
- Preserve provenance IDs to trace any final decision back to source documents.

---

## 5) Control Flow and Failure Handling

```mermaid
flowchart LR
    A[Start run] --> B{Dataset found?}
    B -- No --> C[Prompt widget/manual data placement]
    B -- Yes --> D[Run pipeline]
    C --> D
    D --> E{Per-file processing error?}
    E -- Yes --> F[Capture error in summary and continue]
    E -- No --> G[Continue]
    F --> G
    G --> H{Critical rule/evidence gap?}
    H -- Yes --> I[Decision tends to FAIL or CONDITIONAL]
    H -- No --> J[Decision tends to PASS]
    I --> K[Write outputs]
    J --> K
```

Failure strategy:
- Prefer **graceful degradation** (fallback heuristics) over hard failure.
- Keep per-file fault isolation so one bad scan does not block claim processing.
- Emit actionable diagnostics in summaries for rapid rule/model iteration.
- Date robustness safeguards:
  - `backfill_case_dates(...)`,
  - `normalize_dates_in_rows(...)`,
  - `enforce_minimum_date_fields(...)` for `MG006A`/`SB039A`.

---

## 6) Explainability Strategy

Each final decision should be supported by:
- Rule-level outcomes (what passed/failed).
- Evidence references (which documents/pages support each rule).
- Timeline consistency notes (where chronology supports or weakens the claim).
- Per-page summary rows with:
  - predicted document class,
  - confidence,
  - visual evidence tags,
  - quality signals,
  - text snippet.

This architecture avoids black-box outcomes by keeping intermediate reasoning artifacts reviewable.

---

## 7) Scalability and Maintainability Considerations

- **Scalability**: process claims as independent units; batch by package for efficient output aggregation.
- **Maintainability**: keep rule definitions modular and separated from extraction logic.
- **Portability**: environment-aware path resolution and optional model integrations reduce runtime lock-in.
- **Testability**: each block can be validated with synthetic claim subsets and known expected decisions.

---

## 8) Practical Extension Points

- Add new package codes by extending package metadata/rule sets.
- Improve extraction quality by swapping OCR/model components without changing rule interfaces.
- Introduce confidence calibration thresholds tuned from validation runs.
- Add post-decision QA checks (schema validation, outlier detection, incomplete evidence alerts).

---

## 9) Summary

The architecture is a layered, explainable adjudication pipeline:
- resilient to runtime differences,
- transparent in decision reasoning,
- and aligned to evaluator-ready output contracts.

Its core strength is the strict progression from raw documents -> structured evidence -> policy checks -> explainable decision -> submission artifacts.

Current implementation emphasis (see notebook):
- optional **VLM document classification** with keyword fusion and exportable `classification_audit`,
- stronger fallback behavior under noisy OCR (Tesseract → vision model → filename text),
- strict schema fidelity via `PACKAGE_SCHEMAS` and `validate_output_rows`,
- date completeness (`backfill_case_dates`, `enforce_minimum_date_fields`, SB039A admission-year guard),
- batch export contract for four package JSON filenames plus `validate_batch_outputs` / `pre_submit_hard_stops`.
