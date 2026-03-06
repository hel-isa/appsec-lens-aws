from __future__ import annotations

from abc import ABC, abstractmethod
from datetime import datetime, timezone

from db.mongo import raw_collection


class BaseConnector(ABC):
    tool_name: str = "base"

    @abstractmethod
    async def fetch_findings(self) -> list[dict]:
        raise NotImplementedError

    @abstractmethod
    def normalize(self, raw: dict, raw_document_id: str) -> dict:
        raise NotImplementedError

    async def ingest(self) -> tuple[list[str], list[dict]]:
        raws = await self.fetch_findings()
        ids: list[str] = []
        normalized: list[dict] = []

        for payload in raws:
            document = {
                "source_tool": self.tool_name,
                "payload": payload,
                "ingested_at": datetime.now(timezone.utc),
                "metadata": {"connector": self.tool_name},
            }
            result = await raw_collection.insert_one(document)
            raw_id = str(result.inserted_id)
            ids.append(raw_id)
            normalized.append(self.normalize(payload, raw_id))

        return ids, normalized
