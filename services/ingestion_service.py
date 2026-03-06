from sqlalchemy.dialects.postgresql import insert
from sqlalchemy.orm import Session

from connectors.cnapp.connector import CNAPPConnector
from connectors.ghas.connector import GHASConnector
from connectors.polaris.connector import PolarisConnector
from connectors.sonatype_iq.connector import SonatypeIQConnector
from models.finding import Finding

CONNECTOR_MAP = {
    "sonatype_iq": SonatypeIQConnector,
    "polaris": PolarisConnector,
    "ghas": GHASConnector,
    "cnapp": CNAPPConnector,
}


async def ingest_tool(tool: str, db: Session) -> dict:
    if tool not in CONNECTOR_MAP:
        raise ValueError(f"Unsupported tool: {tool}")

    connector = CONNECTOR_MAP[tool]()
    raw_ids, normalized_records = await connector.ingest()

    for rec in normalized_records:
        stmt = insert(Finding).values(**rec)
        update_cols = {c.name: stmt.excluded[c.name] for c in Finding.__table__.columns if c.name not in {"id", "created_at"}}
        stmt = stmt.on_conflict_do_update(index_elements=["source_tool", "source_record_id"], set_=update_cols)
        db.execute(stmt)

    db.commit()
    return {"tool": tool, "ingested": len(raw_ids), "normalized": len(normalized_records)}
