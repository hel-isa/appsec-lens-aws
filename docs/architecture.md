# appsec-lens-aws MVP architecture

## Data flow
1. Connector authenticates to tool API.
2. Raw payload stored in MongoDB with ingestion metadata.
3. Payload normalized to canonical finding model.
4. Upsert into PostgreSQL normalized table.
5. `/ask` parses intent and queries normalized findings.

## Canonical model
Fields include:
`id, source_tool, source_record_id, cve, cwe, severity, status, application, repository, asset, environment, team_owner, business_unit, first_seen, last_seen, internet_exposed, evidence_url, ticket_id, raw_document_id`.

## Normalization strategy
- Field standardization for names and timestamps.
- Severity normalization: critical/high/medium/low/info/unknown.
- Status normalization: open/fixed/accepted/muted/unknown.
- Ownership normalization via title-casing and mapping hooks.
- Stale handling helper marks records stale by age.
- Reconciliation rule: latest upsert wins per `(source_tool, source_record_id)`.
- Archival recommendation: move findings not seen in 90+ days to a history table.

## Security controls (MVP)
- Config via environment variables only.
- No secrets hardcoded.
- Structured logs recommended for all ingest/ask operations.
- Audit-friendly raw ingestion metadata includes source, connector, timestamp.
- Auth deferred but API layered for future RBAC middleware.
