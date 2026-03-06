from connectors.base import BaseConnector
from services.normalization import finding_id, normalize_name, normalize_severity, normalize_status, parse_datetime


class SonatypeIQConnector(BaseConnector):
    tool_name = "sonatype_iq"

    async def fetch_findings(self) -> list[dict]:
        # TODO: Replace with Sonatype IQ API integration using provided OpenAPI schema.
        return [
            {
                "id": "iq-1",
                "cve": "CVE-2025-12345",
                "cwe": "CWE-79",
                "severity": "high",
                "status": "open",
                "application": "payments-api",
                "repository": "org/payments-api",
                "team_owner": "appsec-platform",
                "last_seen": "2026-01-15T12:00:00Z",
            }
        ]

    def normalize(self, raw: dict, raw_document_id: str) -> dict:
        record_id = str(raw.get("id", "unknown"))
        return {
            "id": finding_id(self.tool_name, record_id),
            "source_tool": self.tool_name,
            "source_record_id": record_id,
            "cve": raw.get("cve"),
            "cwe": raw.get("cwe"),
            "severity": normalize_severity(raw.get("severity")),
            "status": normalize_status(raw.get("status")),
            "application": normalize_name(raw.get("application")),
            "repository": raw.get("repository"),
            "asset": raw.get("asset"),
            "environment": raw.get("environment"),
            "team_owner": normalize_name(raw.get("team_owner")),
            "business_unit": normalize_name(raw.get("business_unit")),
            "first_seen": parse_datetime(raw.get("first_seen")),
            "last_seen": parse_datetime(raw.get("last_seen")),
            "internet_exposed": bool(raw.get("internet_exposed", False)),
            "evidence_url": raw.get("evidence_url"),
            "ticket_id": raw.get("ticket_id"),
            "raw_document_id": raw_document_id,
        }
