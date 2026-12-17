from datetime import datetime, timedelta, timezone

import pytest

from models.finding import FindingStatus, SeverityLevel
from services.normalization import (
    finding_id,
    normalize_name,
    normalize_severity,
    normalize_status,
    parse_datetime,
    stale_if_older_than,
)


@pytest.mark.parametrize(
    ("raw", "expected"),
    [
        ("Critical", SeverityLevel.critical),
        (" HIGH ", SeverityLevel.high),
        ("moderate", SeverityLevel.medium),
        ("informational", SeverityLevel.info),
        ("bogus", SeverityLevel.unknown),
        (None, SeverityLevel.unknown),
        ("", SeverityLevel.unknown),
    ],
)
def test_normalize_severity(raw, expected):
    assert normalize_severity(raw) == expected


@pytest.mark.parametrize(
    ("raw", "expected"),
    [
        ("Active", FindingStatus.open),
        ("closed", FindingStatus.fixed),
        ("accepted", FindingStatus.accepted),
        ("muted", FindingStatus.muted),
        ("wontfix", FindingStatus.unknown),
        (None, FindingStatus.unknown),
    ],
)
def test_normalize_status(raw, expected):
    assert normalize_status(raw) == expected


def test_normalize_name_collapses_whitespace():
    assert normalize_name("  payments   api ") == "Payments Api"
    assert normalize_name(None) is None


def test_parse_datetime_handles_zulu_and_invalid():
    parsed = parse_datetime("2026-01-02T03:04:05Z")
    assert parsed == datetime(2026, 1, 2, 3, 4, 5, tzinfo=timezone.utc)
    assert parse_datetime("not-a-date") is None
    assert parse_datetime(None) is None


def test_finding_id_is_deterministic_and_tool_scoped():
    first = finding_id("ghas", "123")
    assert first == finding_id("ghas", "123")
    assert first != finding_id("polaris", "123")
    assert len(first) == 32


def test_stale_if_older_than():
    now = datetime.now(timezone.utc)
    assert stale_if_older_than(now - timedelta(days=45)) is True
    assert stale_if_older_than(now - timedelta(days=5)) is False
    assert stale_if_older_than(None) is False
