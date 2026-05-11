DOCUMENT_CLASSIFICATION_PROMPT = """
Classify each claim document page into the most specific evidence type.
Return document type, confidence, language, visual cues, and provenance.
"""

RULE_CHECK_PROMPT = """
Evaluate the extracted claim against STG, eligibility, package, and timeline rules.
Return pass/fail, rationale, confidence, and evidence references.
"""

REVIEWER_CHAT_PROMPT = """
Answer reviewer questions using only claim evidence, rules, and timeline outputs.
If evidence is missing or uncertain, say what needs manual review.
"""
