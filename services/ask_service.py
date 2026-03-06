from sqlalchemy import select
from sqlalchemy.orm import Session

from models.finding import Finding, FindingStatus
from services.query_parser import parse_question


def ask_question(question: str, db: Session) -> dict:
    parsed = parse_question(question)
    filters = parsed["filters"]

    query = select(Finding)
    if filters.get("cve"):
        query = query.where(Finding.cve == filters["cve"])
    if filters.get("cwe"):
        query = query.where(Finding.cwe == filters["cwe"])
    if filters.get("severity"):
        query = query.where(Finding.severity == filters["severity"])
    if filters.get("status") == "open":
        query = query.where(Finding.status == FindingStatus.open)

    findings = db.execute(query.limit(100)).scalars().all()
    result_count = len(findings)

    summary = build_grounded_summary(question, filters, findings)
    return {
        "question": question,
        "summary": summary,
        "intent": parsed["intent"],
        "filters": filters,
        "result_count": result_count,
        "findings": [serialize_finding(f) for f in findings],
    }


def build_grounded_summary(question: str, filters: dict, findings: list[Finding]) -> str:
    if filters.get("cve"):
        prefix = "Yes" if findings else "No"
        apps = sorted({f.application for f in findings if f.application})
        teams = sorted({f.team_owner for f in findings if f.team_owner})
        sources = sorted({f.source_tool for f in findings})
        latest = max((f.last_seen for f in findings if f.last_seen), default=None)
        return (
            f"{prefix}. Found {len(findings)} active record(s) for {filters['cve']}. "
            f"Applications: {apps or ['none']}. Source tools: {sources or ['none']}. "
            f"Owner teams: {teams or ['unknown']}. Latest seen: {latest}."
        )

    if not findings:
        return "No matching normalized findings were found."

    criticals = sum(1 for f in findings if f.severity.value == "critical")
    return f"Found {len(findings)} matching findings ({criticals} critical). Summary is grounded in normalized records only."


def serialize_finding(finding: Finding) -> dict:
    return {
        "id": finding.id,
        "source_tool": finding.source_tool,
        "source_record_id": finding.source_record_id,
        "cve": finding.cve,
        "cwe": finding.cwe,
        "severity": finding.severity.value,
        "status": finding.status.value,
        "application": finding.application,
        "repository": finding.repository,
        "asset": finding.asset,
        "environment": finding.environment,
        "team_owner": finding.team_owner,
        "business_unit": finding.business_unit,
        "first_seen": finding.first_seen,
        "last_seen": finding.last_seen,
        "internet_exposed": finding.internet_exposed,
        "evidence_url": finding.evidence_url,
        "ticket_id": finding.ticket_id,
        "raw_document_id": finding.raw_document_id,
    }
