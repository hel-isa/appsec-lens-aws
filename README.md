# VulnScope AI (AWS-focused MVP)

Internal AppSec intelligence MVP that aggregates findings from multiple tools, stores raw + normalized records, and supports natural-language security queries.

## Tech stack
- **API**: FastAPI
- **Language**: Python
- **Raw store**: MongoDB
- **Normalized store**: PostgreSQL
- **Local runtime**: Podman + podman-compose
- **Cloud target**: AWS ECS Fargate + RDS PostgreSQL + EventBridge Scheduler + Secrets Manager + CloudWatch

## Project layout
```
api/                  # FastAPI app entrypoint and schemas
app/                  # app config/templates
connectors/           # connector-based ingestion (sonatype_iq, polaris, ghas, cnapp)
db/                   # MongoDB/PostgreSQL clients
models/               # SQLAlchemy normalized finding model
services/             # normalization, query parsing, ask + ingest services
workers/              # scheduler-oriented ingestion entrypoint
infra/aws/            # AWS deployment notes
infra/azure/          # Azure deployment notes
docs/                 # architecture and normalization strategy
tests/                # sample pytest tests
scripts/              # local run helpers
Containerfile
podman-compose.yml
requirements.txt
```

## Canonical normalized finding model
- id
- source_tool
- source_record_id
- cve
- cwe
- severity
- status
- application
- repository
- asset
- environment
- team_owner
- business_unit
- first_seen
- last_seen
- internet_exposed
- evidence_url
- ticket_id
- raw_document_id

## Local development with Podman
1. Install Podman + podman-compose.
2. Build and run:
   ```bash
   podman-compose up --build
   ```
3. Open API docs at `http://localhost:8000/docs`.
4. UI placeholder at `http://localhost:8000/`.

## API endpoints
- `GET /health`
- `POST /ingest/{tool}` where tool is one of `sonatype_iq`, `polaris`, `ghas`, `cnapp`
- `POST /ask`
- `GET /findings`
- `GET /findings/{id}`

## `/ask` behavior
1. Parse question intent (CVE/CWE/severity/status clues).
2. Query PostgreSQL normalized findings.
3. Return **grounded** summary from only matching records.
4. No autonomous remediation/ticketing/agentic actions.

Example ask payload:
```json
{"question": "Do we currently have CVE-2025-12345?"}
```

## Connector workflow
Each connector:
1. Authenticates to source API (scaffolded; tokens via env vars/secrets).
2. Fetches raw findings.
3. Stores exact payload + ingestion metadata in MongoDB.
4. Normalizes into canonical record.
5. Upserts into PostgreSQL.

## Scheduling guidance
Use one schedule per tool:
- Sonatype IQ: hourly
- Polaris: hourly (or scan-aligned)
- GHAS: every 30–60 minutes
- CNAPP/CSPM: every 2–4 hours

## Security posture (near-production MVP)
- Secrets in env vars or cloud secret stores only.
- Ingestion metadata preserved for auditability.
- Input validation via Pydantic and FastAPI.
- Layered design for future SSO/RBAC middleware.
- Recommend TLS and encrypted DB connections in deployed environments.

## Notes
- Sonatype IQ integration scaffold references the public OpenAPI spec:
  `https://sonatype.github.io/sonatype-documentation/api/iq/latest/iq-api.json`
- Current connectors include deterministic sample fetch behavior for MVP bootstrapping.
