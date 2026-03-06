"""Scheduler entrypoint for per-tool ingestion jobs.

Use EventBridge Scheduler in AWS and per-tool cron schedules in local dev.
"""

import asyncio

from db.postgres import SessionLocal
from services.ingestion_service import ingest_tool


async def run_tool(tool: str):
    db = SessionLocal()
    try:
        result = await ingest_tool(tool, db)
        print(result)
    finally:
        db.close()


if __name__ == "__main__":
    asyncio.run(run_tool("sonatype_iq"))
