import re

SEVERITY_WORDS = {"critical", "high", "medium", "low", "info"}


def parse_question(question: str) -> dict:
    text = question.strip()
    lower = text.lower()

    cve_match = re.search(r"(CVE-\d{4}-\d{4,7})", text, re.IGNORECASE)
    cwe_match = re.search(r"(CWE-\d+)", text, re.IGNORECASE)
    severity = next((s for s in SEVERITY_WORDS if s in lower), None)

    intent = {
        "is_presence_check": bool(cve_match),
        "is_cwe_query": bool(cwe_match),
        "is_severity_query": "vulnerab" in lower and bool(severity),
    }

    filters = {
        "cve": cve_match.group(1).upper() if cve_match else None,
        "cwe": cwe_match.group(1).upper() if cwe_match else None,
        "severity": severity,
        "status": "open" if "current" in lower or "active" in lower else None,
    }
    return {"intent": intent, "filters": filters}
