# Evaluation Criteria Guide - NHA PS1 Auto-Adjudication

## Purpose

This guide defines how to evaluate a PS1 auto-adjudication submission in a consistent, transparent way.  
It helps reviewers assess both **technical correctness** and **decision explainability**.

**Reference artifact:** the starter implementation [`nha_ps1_skeletal_notebook_main.ipynb`](nha_ps1_skeletal_notebook_main.ipynb) defines expected **output filenames**, **per-package JSON list** deliverables, and helper validators (`validate_output_rows`, `validate_batch_outputs`, `pre_submit_hard_stops`) you can mirror when reviewing any submission.

## Evaluation Principles

- Evaluate using reproducible evidence from generated outputs.
- Prioritize correctness before optimization or presentation quality.
- Reward explainable outcomes over opaque predictions.
- Distinguish between critical failures and minor non-blocking issues.
- Validate behavior at claim, package, and aggregate levels.

## Recommended Scoring Framework (100 Points)

1. **Output Contract Compliance (20 points)**
2. **Document Understanding Quality (20 points)**
3. **Rule/STG Compliance Logic (25 points)**
4. **Decision Quality (`PASS`/`CONDITIONAL`/`FAIL`) (20 points)**
5. **Explainability and Auditability (10 points)**
6. **Robustness and Error Handling (5 points)**

---

## 1) Output Contract Compliance (20 points)

### What to check
- Under the submission output root (e.g. `/mnt/databanks/output` or local `output/`): the four aggregate files **`MG064A.json`**, **`SG039C.json`**, **`MG006A.json`**, **`SB039A.json`** exist (each file is a JSON array; an empty array is valid for packages not processed).
- Every object in those arrays has keys in the **exact order** defined by `PACKAGE_SCHEMAS` in the reference notebook (use `validate_output_rows` logic: compare `list(row.keys())` to the expected list).
- Supporting artifacts, if present, should be consistent: `package_csv/*.csv`, `claim_decisions.csv`, `timeline_summary.csv`, `per_page_json/**`, `decisions/**`, `human_readable/**`.
- Record completeness: no missing mandatory fields in final outputs.
- CSV/summary outputs are readable and consistent with JSON.

### Scoring suggestion
- **18-20**: Fully compliant, no schema or completeness issues.
- **12-17**: Minor schema/field gaps, still mostly usable.
- **0-11**: Major contract violations; evaluator cannot reliably consume outputs.

### Common red flags
- Missing any of the four package aggregate JSON files or wrong top-level type (must be a JSON list).
- Key order drift vs `PACKAGE_SCHEMAS` (common evaluator failure mode).
- Inconsistent field names across records.
- Non-parseable JSON or broken structure.

---

## 2) Document Understanding Quality (20 points)

### What to check
- Correct document-type classification across mixed file quality.
- Reasonable extraction of core clinical/admin evidence.
- Handling of scanned/noisy/misaligned pages.
- Low false positives for extra/non-required document detection.

### Scoring suggestion
- **17-20**: Strong classification/extraction with minimal noise impact.
- **11-16**: Moderate quality; occasional misclassification/extraction errors.
- **0-10**: Frequent errors that undermine downstream decisions.

### Common red flags
- Over-reliance on filenames without document content evidence.
- Repeated mislabeling of key mandatory documents.

---

## 3) Rule/STG Compliance Logic (25 points)

### What to check
- Mandatory checks are implemented and consistently applied.
- Timeline coherence is used where policy logic depends on chronology.
- Cross-document consistency checks are present and meaningful.
- Rule outcomes map correctly to policy intent (not superficial matching).

### Scoring suggestion
- **22-25**: Rule implementation is complete, accurate, and policy-aligned.
- **15-21**: Most rules work; some missing depth or edge-case coverage.
- **0-14**: Significant logic gaps, weak policy enforcement.

### Common red flags
- Rules exist but do not influence final decisions.
- No distinction between critical and non-critical rule failures.

---

## 4) Decision Quality (20 points)

### What to check
- `PASS`/`CONDITIONAL`/`FAIL` decisions are consistent with evidence and rules.
- Critical violations correctly push outcomes toward `FAIL`.
- Borderline or partial-evidence claims are sensibly marked `CONDITIONAL`.
- Decision thresholds are stable across similar claim patterns.

### Scoring suggestion
- **17-20**: Decisioning is reliable and policy-consistent.
- **11-16**: Mostly reasonable with some inconsistent outcomes.
- **0-10**: Unstable or weakly justified decision behavior.

### Common red flags
- `PASS` despite missing critical mandatory evidence.
- Excessive `FAIL` outcomes for recoverable/non-critical gaps.

---

## 5) Explainability and Auditability (10 points)

### What to check
- Each decision includes understandable reason statements.
- Rule-level outcomes can be traced to evidence references (notebook merges visual-policy messages into the same flag list as rule outcomes on `ClaimDecision`).
- Timeline output helps a human reviewer validate chronology (`timelines/` and `timeline_summary.csv` in the reference layout).
- Optional **classification audit** on per-page JSON (`_classification_audit`: VLM vs row primary type, mismatch flags) supports debugging document understanding.
- Reviewer can reproduce “why this decision happened.”

### Scoring suggestion
- **9-10**: Clear, complete, reviewer-friendly explanations.
- **6-8**: Partial explainability; some reasoning gaps.
- **0-5**: Opaque decisions with weak or missing rationale.

### Common red flags
- Generic explanations not tied to claim evidence.
- Missing links between failed rules and source documents.

---

## 6) Robustness and Error Handling (5 points)

### What to check
- Pipeline continues when individual files fail processing.
- Failures are logged/reported in output summaries.
- Missing dependency or runtime differences are handled gracefully (e.g. Tesseract absent → model/filename OCR path; no NHA credentials → keyword/VLM-off behavior per `USE_MODEL_DOCUMENT_CLASSIFICATION`).
- Optional **distribution sanity**: reference `pre_submit_hard_stops` flags extreme collapse of `clinical_notes` share or excessive `document_rank == 99` share — useful as a review signal, not a substitute for policy correctness.

### Scoring suggestion
- **5**: Strong resilience and clear diagnostics.
- **3-4**: Basic resilience with limited diagnostics.
- **0-2**: Fragile run behavior; failures halt evaluation.

---

## Evaluation Workflow (Step by Step)

1. Validate that run completed and outputs were generated under the resolved output root.
2. Confirm the four **`{MG064A,SG039C,MG006A,SB039A}.json`** files exist and parse as JSON arrays.
3. Perform schema/contract checks (exact key order per package vs `PACKAGE_SCHEMAS`; optional: run or replicate `validate_batch_outputs`).
4. Sample claims across packages and inspect classification/extraction quality; spot-check `_classification_audit` if per-page JSON is available.
5. Review rule engine outcomes for policy alignment.
6. Compare final decisions against evidence and rule reasons (`claim_decisions.csv` / `decisions/**`).
7. Verify explainability artifacts (HTML summaries under `human_readable/`, timelines).
8. Record category-wise scores and overall score out of 100.
9. Document blocker issues and improvement recommendations.

## Minimum Acceptance Thresholds (Suggested)

- **Output Contract Compliance**: at least 14/20
- **Rule/STG Compliance Logic**: at least 16/25
- **Decision Quality**: at least 12/20
- **Total Score**: at least 65/100

If any critical compliance category falls below threshold, mark submission as **Needs Revision** even if total score is high.

## Reviewer Checklist

- [ ] All four package aggregate JSON files exist (`MG064A.json`, `SG039C.json`, `MG006A.json`, `SB039A.json`) and are JSON arrays.
- [ ] JSON schema and mandatory fields are correct.
- [ ] Package-level outputs align with input package coverage.
- [ ] Document classification is generally reliable.
- [ ] Core evidence extraction supports policy checks.
- [ ] Rule outcomes are coherent and policy-linked.
- [ ] Final decisions align with evidence severity.
- [ ] Explanations are claim-specific and traceable.
- [ ] Timeline is logically ordered and clinically plausible.
- [ ] Errors/failures are handled without collapsing the run.

## Common Feedback Templates

- **Schema issue**: "Output contract mismatch in `<field_name>`; expected `<expected_type>`, found `<observed_type/value>`."
- **Rule gap**: "Mandatory rule `<rule_name>` is not enforced in decision mapping."
- **Decision inconsistency**: "Claim `<id>` marked `PASS` despite missing critical evidence `<evidence_name>`."
- **Explainability gap**: "Decision reason is generic; add evidence-linked rationale with rule identifiers."

## Final Recommendation Labels

- **Accept**: Strong across all critical categories; production-ready for evaluation use.
- **Accept with Improvements**: Meets thresholds, with non-critical refinements needed.
- **Needs Revision**: Fails one or more critical thresholds; rerun after fixes.
