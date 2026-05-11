# Notebook Quick Reference Guide

## 📋 Notebook Structure at a Glance

### **SETUP & CONFIG** (Cells 1-9)
```
Cell 1  │ Markdown  │ Introduction & Deliverables
Cell 2  │ Python    │ Imports & Libraries  
Cell 3  │ Markdown  │ Dataset Download Info
Cell 4  │ Python    │ Data Root Detection
Cell 5  │ Python    │ Configuration (500+ lines)
Cell 6  │ Python    │ Model Test (NHAclient)
Cell 7  │ Python    │ Output Schemas (4 packages)
Cell 8  │ Python    │ Data Models (@dataclass)
Cell 9  │ Markdown  │ Pipeline Stages Overview
```

---

### **DATA INGESTION** (Cells 10-11)
```
Cell 10 │ Python    │ Case Discovery & Inventory
         │           │ - discover_cases()
         │           │ - infer_package_code_from_path()
         │           │ - iter_case_files()
         │           │ - inventory_dataframe()
         │
Cell 11 │ Python    │ File to Page Extraction
         │           │ - extract_pages()
         │           │ PDF rasterization + Image loading
```

---

### **TEXT EXTRACTION & QUALITY** (Cells 12-15)
```
Cell 12 │ Python    │ PDF/Image to Pages
         │           │ PyMuPDF (fitz) for PDF rasterization
         │           │ 2x scaling for better OCR
         │
Cell 13 │ Python    │ OCR (3-tier fallback)
         │           │ 1. NHAclient Vision LLM  
         │           │ 2. Pytesseract
         │           │ 3. Filename keyword fallback
         │
Cell 14 │ Python    │ Page Quality Assessment
         │           │ - Contrast, blur, text density
         │           │ - poor_quality flag
         │
Cell 15 │ Python    │ Visual Cue Detection
         │           │ - Stamps, signatures, QR codes
         │           │ - Implant stickers, photo evidence
```

---

### **DOCUMENT CLASSIFICATION** (Cells 16-19)
```
Cell 16 │ Python    │ Document Type Classification
         │           │ - Keyword matching + scoring
         │           │ - Package constraints
         │           │ - Visual evidence boosting
         │
Cell 17 │ Markdown  │ Entity Extraction Explanation
         │           │
Cell 18 │ Python    │ Date & Age Extraction
         │           │ - find_dates() – 6 date patterns
         │           │ - find_age() – Age validation (0-120)
         │           │ - contains_any() – Keyword check
         │
Cell 19 │ Python    │ (continued) Entity helpers
```

---

### **OUTPUT ROW CREATION** (Cells 20-23)
```
Cell 20 │ Markdown  │ Row Mapping Explanation
         │           │
Cell 21 │ Python    │ Row Initialization
         │           │ - initialize_output_row()
         │           │ - Creates row with all schema keys
         │
Cell 22 │ Python    │ Row Population Logic
         │           │ - populate_row_for_package()
         │           │ - Package-specific evidence filling
         │           │ - Document rank assignment
         │
Cell 23 │ Python    │ Document Ranking
         │           │ - RANK_MAP per package
         │           │ - Importance ordering
```

---

### **TIMELINE & RULES** (Cells 24-30)
```
Cell 24 │ Markdown  │ Episode Timeline Explanation
         │           │
Cell 25 │ Python    │ Timeline Construction
         │           │ - build_episode_timeline()
         │           │ - Chronological ordering
         │           │ - Temporal validation
         │
Cell 26 │ Markdown  │ Rules Engine Explanation
         │           │
Cell 27 │ Python    │ Rules Engine Implementation
         │           │ - run_rules_engine()
         │           │ - Mandatory doc checks
         │           │ - Package-specific rules
         │           │ - Decision generation
         │
Cell 28 │ Python    │ Human-readable Summary
         │           │ - build_human_readable_summary()
         │
Cell 29 │ Python    │ Batch Validation
         │           │ - validate_batch_outputs()
         │           │ - Schema compliance check
         │
Cell 30 │ Python    │ Optional Example JSON Loading
         │           │ - load_example_jsons()
```

---

### **EXPORTERS** (Cells 31-32)
```
Cell 31 │ Python    │ Case-level Export
         │           │ - export_case_outputs()
         │           │ - Writes JSON, CSV, HTML, timeline
         │
Cell 32 │ Python    │ Batch-level Export
         │           │ - export_batch_outputs()
         │           │ - Merges all cases
         │           │ - Creates summary files
```

---

### **MAIN PIPELINE DRIVER** (Cells 33-35)
```
Cell 33 │ Python    │ process_case() – Single Case Pipeline
         │           │ - Full end-to-end per case
         │           │ - Returns: page_results + timeline + decision
         │
Cell 34 │ Python    │ run_batch() – Batch Processing
         │           │ - Applies process_case() to all cases
         │           │ - Respects max_cases_per_package limit
         │
Cell 35 │ Python    │ Notes & Extension Ideas
```

---

### **EXECUTION** (Cells 36-53)
```
Cell 36 │ Markdown  │ Main Runner Section
         │           │
Cell 37 │ Python    │ Runtime Path Resolution
         │           │ - Re-resolve DATA_ROOT
         │           │ - Re-resolve OUTPUT_ROOT
         │
Cell 38 │ Python    │ Data Discovery & Preview
         │           │ - discover_cases()
         │           │ - Display inventory table
         │
Cell 39 │ Python    │ Run Full Pipeline
         │           │ - Execute: run_batch()
         │           │ - Export: export_batch_outputs()
         │           │ - Validate: validate_batch_outputs()
         │           │ - Display sample decision
         │
Cell 40 │ Python    │ Extract Final Objects
         │           │ - FINAL_STRICT_OUTPUTS
         │           │ - FINAL_DECISIONS
         │           │ - FINAL_SUMMARIES
         │           │ - FINAL_TIMELINES
         │           │ - Merge into DataFrames
         │
Cell 41+ │ Python   │ (Empty or experimental)
```

---

## 🔄 Data Flow Diagram

```
FILES IN DISK
    │
    ├─→ discover_cases()
    │   └─→ List of (case_id, [file1, file2, ...])
    │
    ├─→ extract_pages() ×N files
    │   └─→ Page dicts with images
    │
    ├─→ run_ocr() ×N pages
    │   └─→ Extracted text + OCR lines
    │
    ├─→ estimate_page_quality()
    │   detect_visual_elements()
    │   └─→ Quality metrics + visual tags
    │
    ├─→ classify_document_type()
    │   └─→ doc_type + confidence score
    │
    ├─→ populate_row_for_package()
    │   find_dates() + find_age()
    │   └─→ Output row dict per page
    │
    ├─→ aggregate_case_rows()
    │   build_episode_timeline()
    │   └─→ Merged row + timeline events
    │
    └─→ run_rules_engine()
        └─→ ClaimDecision (PASS/CONDITIONAL/FAIL)
            │
            └─→ export_batch_outputs()
                └─→ JSON + CSV + HTML on disk
```

---

## 🎯 Key Functions Reference

### **Ingestion**
```python
discover_cases(data_root)              # Find all cases
iter_case_files(case_dir)              # List files
infer_package_code_from_path(path)     # Get package
```

### **Extraction**
```python
extract_pages(file_path)               # PDF→Pages
run_ocr(page_payload)                  # OCR text
```

### **Quality & Detection**
```python
estimate_page_quality(image, text)     # Quality metrics
detect_visual_elements(image, text)    # Stamps, signatures
```

### **Classification**
```python
classify_document_type(pkg, text, tags) # Doc type
find_dates(text)                       # Extract dates
find_age(text)                         # Extract age
contains_any(text, keywords)           # Keyword match
```

### **Row Creation**
```python
initialize_output_row(pkg, case, file, page)   # Empty row
populate_row_for_package(pkg, page_result)     # Fill row
```

### **Timeline & Decision**
```python
build_episode_timeline(pkg, pages)     # Timeline
run_rules_engine(case, pkg, rows, timeline)    # Decision
```

### **Export**
```python
export_case_outputs(result, output_root)      # Per-case
export_batch_outputs(batch_results, output_root)  # All
```

---

## 📊 Data Structures

### **PageResult** (Per-page analysis)
```
case_id: str
file_name: str
page_number: int
extracted_text: str              ← From OCR
doc_type: str                    ← From classify_document_type()
doc_type_confidence: float       ← 0.0-1.0
visual_tags: Dict                ← Stamps, signatures, etc.
quality: Dict                    ← Contrast, blur, text length
entities: Dict                   ← Dates, age
output_row: Dict                 ← Final output row
evidence: Dict                   ← For human review
```

### **TimelineEvent** (Episode timeline)
```
sequence: int                    ← Order (1, 2, 3, ...)
event_type: str                  ← "Admission", "Procedure", etc.
date: Optional[str]              ← When it happened
source_document: str             ← "file.pdf p2"
temporal_validity: str           ← "Valid" or "Out of order"
evidence: Dict                   ← Supporting details
```

### **ClaimDecision** (Final decision)
```
case_id: str
package_code: str
decision: str                    ← "PASS" | "CONDITIONAL" | "FAIL"
confidence: float                ← 0.35-1.0
reasons: List[str]               ← Explanation chain
missing_documents: List[str]
rule_flags: List[str]
timeline_flags: List[str]
```

---

## 📦 Output Files Generated

```
output/
├── claim_decisions.csv
│   └─ All case decisions across packages
├── timeline_summary.csv
│   └─ All timeline events combined
├── package_csv/
│   ├── MG064A.csv
│   ├── SG039C.csv
│   ├── MG006A.csv
│   └── SB039A.csv
├── per_page_json/
│   ├── MG064A/
│   │   ├── case_001.json
│   │   ├── case_002.json
│   │   └── ...
│   ├── SG039C/
│   ├── MG006A/
│   └── SB039A/
├── human_readable/
│   ├── MG064A/
│   │   ├── case_001.html
│   │   └── ...
│   └── ...
├── timelines/
│   ├── MG064A/
│   │   ├── case_001.csv
│   │   └── ...
│   └── ...
└── decisions/
    ├── MG064A/
    │   ├── case_001.json
    │   └── ...
    └── ...
```

---

## ⚙️ Configuration Variables

```python
# Data paths
DATA_ROOT                  # Where claim files live
OUTPUT_ROOT               # Where to save results
NOTEBOOK_DIR              # Path to notebook folder

# Processing
RUN_FULL_DATASET = True   # True = all cases, False = sample
SMOKE_CASES_PER_PACKAGE = 1
SMOKE_FILES_PER_CASE = 4

# Models
NHA_CLIENT                # Vision LLM (if available)
DEFAULT_MODEL = "Ministral 3B"
DEFAULT_TEXT_MODEL
DEFAULT_IMAGE_MODEL

# File types
SUPPORTED_EXTENSIONS = {".pdf", ".png", ".jpg", ...}
IMAGE_EXTENSIONS = {".png", ".jpg", ".jpeg", ...}

# Packages
PACKAGE_CODES = ["MG064A", "SG039C", "MG006A", "SB039A"]
PACKAGE_SCHEMAS = {...}  # Exact column orders
PACKAGE_ALLOWED_TYPES = {...}  # Doc types per package

# Rules
MANDATORY_DOCS = {...}    # Required documents per package
RANK_MAP = {...}          # Document importance rankings
```

---

## 🚀 Quick Start

### Run Quick Test (1 case per package):
```python
RUN_FULL_DATASET = False
# Then run cells 38-40
```

### Run Full Dataset:
```python
RUN_FULL_DATASET = True
# Then run cells 38-40
```

### Access Results:
```python
# After execution:
FINAL_DECISIONS        # Dict of all decisions
FINAL_DECISIONS_DF     # DataFrame view
FINAL_STRICT_OUTPUTS   # All output rows
FINAL_SUMMARIES        # Human-readable tables
```

---

## 🔍 Package Details at a Glance

### **MG064A** (Anemia Management)
- **Documents:** clinical_notes, cbc_hb_report, indoor_case, treatment_details, post_hb_report, discharge_summary
- **Evidence:** severe_anemia, common_signs, significant_signs, life_threatening_signs
- **Key Rule:** At least one anemia severity indicator required

### **SG039C** (Cholecystectomy)
- **Documents:** clinical_notes, usg_report, lft_report, operative_notes, pre_anesthesia, discharge_summary, photo_evidence, histopathology
- **Evidence:** clinical_condition, usg_calculi, pain_present, previous_surgery
- **Key Rule:** usg_calculi (gallstone evidence) required

### **MG006A** (Fever/Infection)
- **Documents:** clinical_notes, investigation_pre, vitals_treatment, investigation_post, discharge_summary
- **Evidence:** fever, symptoms, pre_date, post_date, poor_quality
- **Key Rule:** Fever evidence required

### **SB039A** (Joint Replacement)
- **Documents:** clinical_notes, xray_ct_knee, indoor_case, operative_notes, implant_invoice, post_op_photo, post_op_xray, discharge_summary
- **Evidence:** arthritis_type, post_op_implant_present, age_valid, doa, dod
- **Key Rule:** Patient age ≥18 AND implant evidence required

---

## 🛡️ Validation Layers

1. **Schema Validation:** Exact keys + order match package specs
2. **Structural Validation:** All mandatory keys present
3. **Business Logic Validation:** Required documents + clinical rules
4. **Temporal Validation:** Timeline coherence + date ordering
5. **Confidence Scoring:** Evidence-backed decision confidence

---

## 💡 Pro Tips

✅ **Use SMOKE mode first** to test without long wait
✅ **Monitor `OUTPUT_ROOT`** for generated files in real-time
✅ **Check `inventory_dataframe()`** to preview data structure
✅ **Review `VALIDATION_REPORT`** for schema issues
✅ **Use `render_decision_report()`** to inspect sample result
✅ **Access `FINAL_*` variables** after execution for analysis

---

## 📚 Documentation References

- **TECHNICAL.md** – Architecture, models, algorithms
- **NOTEBOOK_WALKTHROUGH.md** – Detailed cell-by-cell explanation
- **This file** – Quick reference & structure overview

---

**Want to dive deeper? Check NOTEBOOK_WALKTHROUGH.md for cell-by-cell details!**
