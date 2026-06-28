from typing import Any

from fastapi import APIRouter, HTTPException, status
from pydantic import BaseModel, Field

from api.reports.controller import ReportController

router = APIRouter()


class ReportIngestRequest(BaseModel):
    records: list[dict[str, Any]] = Field(default_factory=list)


class ReportSearchRequest(BaseModel):
    query: str
    limit: int = Field(default=20, ge=1, le=100)


@router.post("/ingest", status_code=status.HTTP_201_CREATED)
async def ingest_reports(payload: ReportIngestRequest) -> dict[str, Any]:
    if not payload.records:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Se requiere al menos un registro.")
    results = await ReportController.upsert_records(payload.records)
    return {"count": len(results), "results": results}


@router.post("/search")
async def search_reports(payload: ReportSearchRequest) -> dict[str, Any]:
    if not payload.query.strip():
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="La consulta no puede estar vacía.")
    results = await ReportController.search_records(payload.query, payload.limit)
    return {"count": len(results), "results": results}


@router.get("/stats")
async def report_stats(recent_limit: int = 10) -> dict[str, Any]:
    if recent_limit < 1 or recent_limit > 50:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="recent_limit debe estar entre 1 y 50.")
    return await ReportController.get_stats(recent_limit)
