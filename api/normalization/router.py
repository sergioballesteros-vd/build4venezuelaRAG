from typing import Any

from fastapi import APIRouter
from pydantic import BaseModel, Field

from modules.normalization import dedupe_records, normalize_record

router = APIRouter()


class NormalizeRequest(BaseModel):
    record: dict[str, Any]


class DedupeRequest(BaseModel):
    records: list[dict[str, Any]] = Field(default_factory=list)


@router.post("/record")
async def normalize(payload: NormalizeRequest) -> dict[str, Any]:
    normalized = normalize_record(payload.record)
    return {"record": normalized}


@router.post("/batch")
async def dedupe(payload: DedupeRequest) -> dict[str, Any]:
    normalized = dedupe_records(payload.records)
    return {"count": len(normalized), "records": normalized}
