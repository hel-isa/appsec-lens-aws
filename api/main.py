from fastapi import Depends, FastAPI, HTTPException, Query, Request
from fastapi.responses import HTMLResponse
from fastapi.templating import Jinja2Templates
from sqlalchemy import select
from sqlalchemy.orm import Session

from api.schemas import AskRequest, AskResponse, FindingResponse, IngestResponse
from db.postgres import Base, engine, get_db
from models.finding import Finding
from services.ask_service import ask_question, serialize_finding
from services.ingestion_service import ingest_tool

Base.metadata.create_all(bind=engine)

app = FastAPI(title="appsec-lens-aws", version="0.1.0")
templates = Jinja2Templates(directory="app/templates")


@app.get("/", response_class=HTMLResponse)
def home(request: Request):
    return templates.TemplateResponse("index.html", {"request": request})


@app.get("/health")
def health() -> dict:
    return {"status": "ok"}


@app.post("/ask", response_model=AskResponse)
def ask(payload: AskRequest, db: Session = Depends(get_db)):
    return ask_question(payload.question, db)


@app.post("/ingest/{tool}", response_model=IngestResponse)
async def ingest(tool: str, db: Session = Depends(get_db)):
    try:
        return await ingest_tool(tool, db)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


@app.get("/findings", response_model=list[FindingResponse])
def list_findings(
    cve: str | None = Query(default=None),
    cwe: str | None = Query(default=None),
    severity: str | None = Query(default=None),
    db: Session = Depends(get_db),
):
    query = select(Finding)
    if cve:
        query = query.where(Finding.cve == cve)
    if cwe:
        query = query.where(Finding.cwe == cwe)
    if severity:
        query = query.where(Finding.severity == severity)
    findings = db.execute(query.limit(200)).scalars().all()
    return [serialize_finding(f) for f in findings]


@app.get("/findings/{finding_id}", response_model=FindingResponse)
def get_finding(finding_id: str, db: Session = Depends(get_db)):
    finding = db.get(Finding, finding_id)
    if not finding:
        raise HTTPException(status_code=404, detail="Finding not found")
    return serialize_finding(finding)
