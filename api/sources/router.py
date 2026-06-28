from typing import Any

from fastapi import APIRouter, HTTPException, status
from pydantic import BaseModel, Field

from api.reports.controller import ReportController
from modules.source_fetchers import extract_records, fetch_json_payload

router = APIRouter()

REPORTE_VE_URL = "https://ve.crafter.run/api/reports"


class JsonSourceIngestRequest(BaseModel):
    source_url: str = Field(..., min_length=1)
    source_name: str = Field(..., min_length=1)
    limit: int = Field(default=100, ge=1, le=500)


class ReportVeIngestRequest(BaseModel):
    limit: int = Field(default=100, ge=1, le=500)


@router.post("/json", status_code=status.HTTP_201_CREATED)
async def ingest_json_source(payload: JsonSourceIngestRequest) -> dict[str, Any]:
    try:
        raw_payload = fetch_json_payload(payload.source_url)
    except Exception as exc:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=f"No se pudo leer el JSON: {exc}") from exc

    records = extract_records(raw_payload)[: payload.limit]
    if not records:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="No se encontraron registros JSON utilizables.")

    adapted_records: list[dict[str, Any]] = []
    for record in records:
        adapted = dict(record)
        adapted.setdefault("source", payload.source_name)
        adapted.setdefault("source_name", payload.source_name)
        adapted.setdefault("source_url", payload.source_url)
        adapted_records.append(adapted)

    results = await ReportController.upsert_records(adapted_records)
    return {
        "source_name": payload.source_name,
        "source_url": payload.source_url,
        "count": len(results),
        "results": results,
    }


@router.post("/reporte-ve", status_code=status.HTTP_201_CREATED)
async def ingest_reporte_ve(payload: ReportVeIngestRequest) -> dict[str, Any]:
    try:
        raw_payload = fetch_json_payload(REPORTE_VE_URL)
    except Exception as exc:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=f"No se pudo leer el feed público: {exc}") from exc

    records = extract_records(raw_payload)[: payload.limit]
    if not records:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="No se encontraron reportes utilizables.")

    adapted_records: list[dict[str, Any]] = []
    for record in records:
        adapted = dict(record)
        adapted.setdefault("source", "reporte-ve")
        adapted.setdefault("source_name", "reporte-ve")
        adapted.setdefault("source_url", REPORTE_VE_URL)
        adapted_records.append(adapted)

    results = await ReportController.upsert_records(adapted_records)
    return {
        "source_name": "reporte-ve",
        "source_url": REPORTE_VE_URL,
        "count": len(results),
        "results": results,
    }
