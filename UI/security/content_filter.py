from __future__ import annotations


def filter_sensitive_content(text: str) -> str:
    return text.replace("AADHAR", "REDACTED_ID").replace("AADHAAR", "REDACTED_ID")
