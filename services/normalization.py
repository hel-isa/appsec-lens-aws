from __future__ import annotations

from datetime import datetime, timezone
from hashlib import sha256

from models.finding import FindingStatus, SeverityLevel

SEVERITY_MAP = {
    "critical": SeverityLevel.critical,
    "high": SeverityLevel.high,
    "medium": SeverityLevel.medium,
    "moderate": SeverityLevel.medium,
    "low": SeverityLevel.low,
    "info": SeverityLevel.info,
    "informational": SeverityLevel.info,
}

STATUS_MAP = {
    "open": FindingStatus.open,
    "active": FindingStatus.open,
    "fixed": FindingStatus.fixed,
    "closed": FindingStatus.fixed,
    "accepted": FindingStatus.accepted,
    "muted": FindingStatus.muted,
}


def normalize_name(value: str | None) -> str | None:
    if not value:
        return None
    return " ".join(value.strip().split()).title()


def normalize_severity(value: str | None) -> SeverityLevel:
    if not value:
        return SeverityLevel.unknown
    return SEVERITY_MAP.get(value.strip().lower(), SeverityLevel.unknown)


def normalize_status(value: str | None) -> FindingStatus:
    if not value:
        return FindingStatus.unknown
    return STATUS_MAP.get(value.strip().lower(), FindingStatus.unknown)


def parse_datetime(value: str | None) -> datetime | None:
    if not value:
        return None
    try:
        return datetime.fromisoformat(value.replace("Z", "+00:00"))
    except ValueError:
        return None


def finding_id(source_tool: str, source_record_id: str) -> str:
    digest = sha256(f"{source_tool}:{source_record_id}".encode("utf-8")).hexdigest()
    return digest[:32]


def stale_if_older_than(last_seen: datetime | None, days: int = 30) -> bool:
    if not last_seen:
        return False
    age = datetime.now(timezone.utc) - last_seen.astimezone(timezone.utc)
    return age.days > days
