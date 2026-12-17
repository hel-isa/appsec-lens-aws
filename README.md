# appsec-lens-aws (AWS-focused MVP)

Internal AppSec intelligence MVP that aggregates findings from multiple tools, stores raw + normalized records, and supports natural-language security queries.

[![Tests](https://github.com/hel-isa/appsec-lens-aws/actions/workflows/tests.yml/badge.svg)](https://github.com/hel-isa/appsec-lens-aws/actions/workflows/tests.yml)
[![CodeQL](https://github.com/hel-isa/appsec-lens-aws/actions/workflows/codeql.yml/badge.svg)](https://github.com/hel-isa/appsec-lens-aws/actions/workflows/codeql.yml)

## Why this exists
Security teams running several scanners (SCA, SAST, GitHub Advanced Security, CNAPP) end up with the same vulnerability reported four ways, with four severity scales and no shared owner. Answering a simple question such as "are we exposed to CVE-X, and who owns the fix?" means logging into every tool. appsec-lens-aws pulls those findings into one normalized model so that question has one grounded answer.

## Architecture
```mermaid
flowchart LR
    subgraph Sources
        IQ[Sonatype IQ]
        PO[Polaris]
        GH[GHAS]
        CN[CNAPP / CSPM]
    end
    SCH[EventBridge Scheduler] --> W[Ingest worker]
    IQ & PO & GH & CN --> W
    W -->|exact payload + metadata| M[(MongoDB raw store)]
    W -->|normalize + upsert| P[(PostgreSQL normalized findings)]
    U[Analyst] -->|POST /ask, GET /findings| API[FastAPI]
    API --> QP[Intent parser]
    QP --> P
    API -->|grounded answer| U
```

## Design decisions and trade-offs
| Decision | Why | Trade-off |
|---|---|---|
| Keep raw payloads in MongoDB alongside the normalized table | Every normalized record can be traced back to the exact source payload for audits and re-normalization | Two stores to run and back up |
| One canonical finding model in PostgreSQL | Cross-tool queries (CVE, CWE, owner, exposure) become simple SQL | Tool-specific fields are dropped from the normalized view (still in raw store) |
| Deterministic finding id = hash of `source_tool:source_record_id` | Re-ingesting is idempotent; latest upsert wins | No automatic de-duplication of the same CVE across tools yet |
| Rule-based intent parsing for `/ask`, no LLM in the loop | Answers are grounded only in stored records and are reproducible | Narrower question coverage than free-form NL |
| Read-only: no autonomous ticketing or remediation | Keeps blast radius small for an MVP that holds sensitive security data | Humans still route the work |
| Scheduled pull per tool instead of webhooks | Works with every source API and is easy to reason about | Data is minutes to hours old |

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

## Running tests
```bash
pip install -r requirements.txt pytest
POSTGRES_DSN=postgresql+psycopg2://appsec_lens_aws:appsec_lens_aws@localhost:5432/appsec_lens_aws pytest -q
```
The health test needs PostgreSQL (`podman-compose up postgres`); the normalization and query-parser tests run without it. CI runs the full suite against a PostgreSQL service container.

## Notes
- Sonatype IQ integration scaffold references the public OpenAPI spec:
  `https://sonatype.github.io/sonatype-documentation/api/iq/latest/iq-api.json`
- Current connectors include deterministic sample fetch behavior for MVP bootstrapping.
