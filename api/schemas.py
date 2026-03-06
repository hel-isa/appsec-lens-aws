from datetime import datetime
from pydantic import BaseModel, Field


class AskRequest(BaseModel):
    question: str = Field(min_length=3)


class AskResponse(BaseModel):
    question: str
    summary: str
    intent: dict
    filters: dict
    result_count: int
    findings: list[dict]


class IngestResponse(BaseModel):
    tool: str
    ingested: int
    normalized: int


class FindingResponse(BaseModel):
    id: str
    source_tool: str
    source_record_id: str
    cve: str | None = None
    cwe: str | None = None
    severity: str
    status: str
    application: str | None = None
    repository: str | None = None
    asset: str | None = None
    environment: str | None = None
    team_owner: str | None = None
    business_unit: str | None = None
    first_seen: datetime | None = None
    last_seen: datetime | None = None
    internet_exposed: bool
    evidence_url: str | None = None
    ticket_id: str | None = None
    raw_document_id: str | None = None
