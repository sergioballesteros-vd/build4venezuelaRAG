from __future__ import annotations

import json
import uuid
from typing import Any

from db.client import db
from modules.normalization import normalize_record


class ReportController:
    @staticmethod
    def _row_value(row: Any, key: str, default: Any = None) -> Any:
        if row is None:
            return default
        if isinstance(row, dict):
            return row.get(key, default)
        try:
            return row[key]
        except Exception:
            return getattr(row, key, default)

    @staticmethod
    def _json_list(value: Any) -> list[str]:
        if value is None:
            return []
        if isinstance(value, list):
            return [str(item) for item in value if item not in (None, "")]
        if isinstance(value, str):
            try:
                parsed = json.loads(value)
            except json.JSONDecodeError:
                return [value] if value else []
            return ReportController._json_list(parsed)
        if isinstance(value, tuple):
            return ReportController._json_list(list(value))
        return [str(value)]

    @staticmethod
    def _merge_sources(existing: Any, incoming: list[str]) -> list[str]:
        merged: list[str] = []
        for source in ReportController._json_list(existing) + incoming:
            if source and source not in merged:
                merged.append(source)
        return merged

    @classmethod
    async def upsert_records(cls, records: list[dict[str, Any]]) -> list[dict[str, Any]]:
        results: list[dict[str, Any]] = []

        async with db.tx() as tx:
            for raw_record in records:
                normalized = normalize_record(raw_record)
                record_key = normalized["record_key"]
                existing_rows = await tx.query_raw(
                    '''
                    SELECT
                        "id",
                        "record_key",
                        "source_record_id",
                        "full_name",
                        "identity_id",
                        "location",
                        "status",
                        "summary",
                        "category",
                        "severity",
                        "estado",
                        "municipio",
                        "parroquia",
                        "lat",
                        "lng",
                        "source",
                        "source_url",
                        "sources",
                        "raw_payload"
                    FROM "reporte_normalizado"
                    WHERE "record_key" = $1
                    LIMIT 1;
                    ''',
                    record_key,
                )
                existing = existing_rows[0] if existing_rows else None
                incoming_sources = [normalized["source"]] if normalized["source"] else []

                if existing:
                    merged_sources = cls._merge_sources(cls._row_value(existing, "sources"), incoming_sources)
                    merged = {
                        "source_record_id": normalized["source_record_id"] or cls._row_value(existing, "source_record_id") or "",
                        "full_name": normalized["full_name"] or cls._row_value(existing, "full_name") or "",
                        "identity_id": normalized["identity_id"] or cls._row_value(existing, "identity_id") or "",
                        "location": normalized["location"] or cls._row_value(existing, "location") or "",
                        "status": normalized["status"] or cls._row_value(existing, "status") or "",
                        "summary": normalized["summary"] or cls._row_value(existing, "summary") or "",
                        "category": normalized["category"] or cls._row_value(existing, "category") or "",
                        "severity": normalized["severity"] or cls._row_value(existing, "severity") or "",
                        "estado": normalized["estado"] or cls._row_value(existing, "estado") or "",
                        "municipio": normalized["municipio"] or cls._row_value(existing, "municipio") or "",
                        "parroquia": normalized["parroquia"] or cls._row_value(existing, "parroquia") or "",
                        "lat": normalized["lat"] if normalized["lat"] is not None else cls._row_value(existing, "lat"),
                        "lng": normalized["lng"] if normalized["lng"] is not None else cls._row_value(existing, "lng"),
                        "source": normalized["source"] or cls._row_value(existing, "source") or "",
                        "source_url": normalized["source_url"] or cls._row_value(existing, "source_url") or "",
                        "sources": json.dumps(merged_sources),
                        "raw_payload": json.dumps(raw_record),
                    }
                    await tx.execute_raw(
                        '''
                        UPDATE "reporte_normalizado"
                        SET
                            "source_record_id" = $2,
                            "full_name" = $3,
                            "identity_id" = $4,
                            "location" = $5,
                            "status" = $6,
                            "summary" = $7,
                            "category" = $8,
                            "severity" = $9,
                            "estado" = $10,
                            "municipio" = $11,
                            "parroquia" = $12,
                            "lat" = $13,
                            "lng" = $14,
                            "source" = $15,
                            "source_url" = $16,
                            "sources" = CAST($17 AS jsonb),
                            "raw_payload" = CAST($18 AS jsonb),
                            "updated_at" = CURRENT_TIMESTAMP
                        WHERE "record_key" = $1;
                        ''',
                        record_key,
                        merged["source_record_id"],
                        merged["full_name"],
                        merged["identity_id"],
                        merged["location"],
                        merged["status"],
                        merged["summary"],
                        merged["category"],
                        merged["severity"],
                        merged["estado"],
                        merged["municipio"],
                        merged["parroquia"],
                        merged["lat"],
                        merged["lng"],
                        merged["source"],
                        merged["source_url"],
                        merged["sources"],
                        merged["raw_payload"],
                    )
                    results.append({"record_key": record_key, "action": "updated"})
                    continue

                await tx.execute_raw(
                    '''
                    INSERT INTO "reporte_normalizado" (
                        "id",
                        "record_key",
                        "source_record_id",
                        "full_name",
                        "identity_id",
                        "location",
                        "status",
                        "summary",
                        "category",
                        "severity",
                        "estado",
                        "municipio",
                        "parroquia",
                        "lat",
                        "lng",
                        "source",
                        "source_url",
                        "sources",
                        "raw_payload"
                    )
                    VALUES (
                        $1,
                        $2,
                        $3,
                        $4,
                        $5,
                        $6,
                        $7,
                        $8,
                        $9,
                        $10,
                        $11,
                        $12,
                        $13,
                        $14,
                        $15,
                        $16,
                        $17,
                        CAST($18 AS jsonb),
                        CAST($19 AS jsonb)
                    );
                    ''',
                    str(uuid.uuid4()),
                    record_key,
                    normalized["source_record_id"],
                    normalized["full_name"],
                    normalized["identity_id"],
                    normalized["location"],
                    normalized["status"],
                    normalized["summary"],
                    normalized["category"],
                    normalized["severity"],
                    normalized["estado"],
                    normalized["municipio"],
                    normalized["parroquia"],
                    normalized["lat"],
                    normalized["lng"],
                    normalized["source"],
                    normalized["source_url"],
                    json.dumps(incoming_sources),
                    json.dumps(raw_record),
                )
                results.append({"record_key": record_key, "action": "inserted"})

        return results

    @classmethod
    async def search_records(cls, query: str, limit: int = 20) -> list[dict[str, Any]]:
        term = f"%{query.strip()}%"
        rows = await db.query_raw(
            '''
            SELECT
                "id",
                "record_key",
                "source_record_id",
                "full_name",
                "identity_id",
                "location",
                "status",
                "summary",
                "category",
                "severity",
                "estado",
                "municipio",
                "parroquia",
                "lat",
                "lng",
                "source",
                "source_url",
                "sources",
                "created_at",
                "updated_at"
            FROM "reporte_normalizado"
            WHERE
                "record_key" ILIKE $1 OR
                COALESCE("source_record_id", '') ILIKE $1 OR
                COALESCE("full_name", '') ILIKE $1 OR
                COALESCE("identity_id", '') ILIKE $1 OR
                COALESCE("location", '') ILIKE $1 OR
                COALESCE("status", '') ILIKE $1 OR
                COALESCE("summary", '') ILIKE $1 OR
                COALESCE("category", '') ILIKE $1 OR
                COALESCE("severity", '') ILIKE $1 OR
                COALESCE("estado", '') ILIKE $1 OR
                COALESCE("municipio", '') ILIKE $1 OR
                COALESCE("parroquia", '') ILIKE $1 OR
                COALESCE("source", '') ILIKE $1
            ORDER BY "updated_at" DESC
            LIMIT $2;
            ''',
            term,
            limit,
        )
        return [dict(row) if not isinstance(row, dict) else row for row in rows]

    @classmethod
    async def get_stats(cls, recent_limit: int = 10) -> dict[str, Any]:
        totals = await db.query_raw(
            '''
            SELECT
                COUNT(*)::int AS total,
                COUNT(*) FILTER (WHERE "source" = 'reporte-ve')::int AS reporte_ve,
                COUNT(*) FILTER (WHERE "source" IS NOT NULL AND "source" <> '')::int AS with_source
            FROM "reporte_normalizado";
            '''
        )

        category_rows = await db.query_raw(
            '''
            SELECT COALESCE("category", 'unknown') AS "key", COUNT(*)::int AS "count"
            FROM "reporte_normalizado"
            GROUP BY COALESCE("category", 'unknown')
            ORDER BY "count" DESC, "key" ASC;
            '''
        )

        estado_rows = await db.query_raw(
            '''
            SELECT COALESCE("estado", 'unknown') AS "key", COUNT(*)::int AS "count"
            FROM "reporte_normalizado"
            GROUP BY COALESCE("estado", 'unknown')
            ORDER BY "count" DESC, "key" ASC;
            '''
        )

        severity_rows = await db.query_raw(
            '''
            SELECT COALESCE("severity", 'unknown') AS "key", COUNT(*)::int AS "count"
            FROM "reporte_normalizado"
            GROUP BY COALESCE("severity", 'unknown')
            ORDER BY "count" DESC, "key" ASC;
            '''
        )

        recent_rows = await db.query_raw(
            '''
            SELECT
                "record_key",
                "source_record_id",
                "summary",
                "category",
                "severity",
                "estado",
                "municipio",
                "parroquia",
                "source",
                "created_at",
                "updated_at"
            FROM "reporte_normalizado"
            ORDER BY "updated_at" DESC
            LIMIT $1;
            ''',
            recent_limit,
        )

        total_row = totals[0] if totals else {}
        return {
            "total": cls._row_value(total_row, "total", 0),
            "reporte_ve": cls._row_value(total_row, "reporte_ve", 0),
            "with_source": cls._row_value(total_row, "with_source", 0),
            "by_category": [dict(row) if not isinstance(row, dict) else row for row in category_rows],
            "by_estado": [dict(row) if not isinstance(row, dict) else row for row in estado_rows],
            "by_severity": [dict(row) if not isinstance(row, dict) else row for row in severity_rows],
            "recent": [dict(row) if not isinstance(row, dict) else row for row in recent_rows],
        }
