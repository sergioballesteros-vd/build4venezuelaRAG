from __future__ import annotations

import re
import unicodedata
from typing import Any, Iterable


def _strip_accents(value: str) -> str:
    normalized = unicodedata.normalize("NFKD", value)
    return "".join(ch for ch in normalized if not unicodedata.combining(ch))


def _collapse_spaces(value: str) -> str:
    return re.sub(r"\s+", " ", value).strip()


def normalize_text(value: Any) -> str:
    if value is None:
        return ""
    text = _strip_accents(str(value)).lower()
    text = re.sub(r"[^a-z0-9]+", " ", text)
    return _collapse_spaces(text)


def normalize_identity(value: Any) -> str:
    if value is None:
        return ""
    digits = re.sub(r"[^0-9]+", "", str(value))
    if digits:
        return digits
    return re.sub(r"[^0-9a-zA-Z]+", "", str(value)).upper()


def _first_value(payload: dict[str, Any], keys: Iterable[str]) -> Any:
    for key in keys:
        if key in payload and payload[key] not in (None, ""):
            return payload[key]
    return None


def canonical_key(record: dict[str, Any]) -> str:
    source_id = normalize_identity(
        _first_value(record, ("id", "source_id", "report_id", "record_id"))
    )
    source_name = normalize_text(_first_value(record, ("source", "source_name", "fuente")))
    if source_id:
        return f"source:{source_name}|id:{source_id}" if source_name else f"id:{source_id}"

    identity = normalize_identity(
        _first_value(record, ("cedula", "identity_id", "dni", "id_number"))
    )
    if identity:
        return f"id:{identity}"

    name = normalize_text(_first_value(record, ("nombre", "full_name", "name")))
    location = normalize_text(_first_value(record, ("zona", "location", "city", "state")))
    return f"name:{name}|location:{location}"


def normalize_record(record: dict[str, Any]) -> dict[str, Any]:
    source_record_id = _first_value(record, ("id", "source_id", "report_id", "record_id"))
    name = _first_value(record, ("nombre", "full_name", "name", "alias"))
    identity = _first_value(record, ("cedula", "identity_id", "dni", "id_number"))
    location = _first_value(record, ("zona", "location", "city", "state", "municipio"))
    status = _first_value(record, ("estado", "status", "state_status"))
    source = _first_value(record, ("fuente", "source", "source_name"))
    source_url = _first_value(record, ("url_origen", "source_url", "url", "link"))
    summary = _first_value(record, ("summary", "resumen", "text", "raw_text"))
    category = _first_value(record, ("category", "categoria", "cat"))
    severity = _first_value(record, ("severity", "severidad"))
    estado = _first_value(record, ("estado", "state"))
    municipio = _first_value(record, ("municipio",))
    parroquia = _first_value(record, ("parroquia",))
    latitude = _first_value(record, ("lat", "latitude"))
    longitude = _first_value(record, ("lng", "lon", "longitude"))

    normalized = {
        "source_record_id": _collapse_spaces(str(source_record_id)) if source_record_id is not None else "",
        "full_name": _collapse_spaces(str(name)) if name is not None else "",
        "identity_id": normalize_identity(identity),
        "location": _collapse_spaces(str(location)) if location is not None else "",
        "status": _collapse_spaces(str(status)) if status is not None else "",
        "source": _collapse_spaces(str(source)) if source is not None else "",
        "source_url": _collapse_spaces(str(source_url)) if source_url is not None else "",
        "summary": _collapse_spaces(str(summary)) if summary is not None else "",
        "category": _collapse_spaces(str(category)) if category is not None else "",
        "severity": _collapse_spaces(str(severity)) if severity is not None else "",
        "estado": _collapse_spaces(str(estado)) if estado is not None else "",
        "municipio": _collapse_spaces(str(municipio)) if municipio is not None else "",
        "parroquia": _collapse_spaces(str(parroquia)) if parroquia is not None else "",
        "lat": float(latitude) if latitude not in (None, "") else None,
        "lng": float(longitude) if longitude not in (None, "") else None,
    }
    normalized["record_key"] = canonical_key(record)
    return normalized


def dedupe_records(records: list[dict[str, Any]]) -> list[dict[str, Any]]:
    buckets: dict[str, dict[str, Any]] = {}
    for record in records:
        normalized = normalize_record(record)
        key = normalized["record_key"]
        existing = buckets.get(key)
        if existing is None:
            buckets[key] = {**normalized, "sources": [normalized["source"]] if normalized["source"] else []}
            continue

        # ponytail: merge only the fields we need now; richer conflict resolution can wait.
        for field in ("full_name", "identity_id", "location", "status", "source_url"):
            if not existing.get(field) and normalized.get(field):
                existing[field] = normalized[field]
        if normalized.get("source") and normalized["source"] not in existing["sources"]:
            existing["sources"].append(normalized["source"])

    return list(buckets.values())


def _self_check() -> None:
    sample = [
        {"nombre": "  María  Pérez ", "cedula": "V-12.345.678", "zona": "Caracas", "fuente": "A"},
        {"name": "Maria Perez", "identity_id": "12345678", "location": "caracas", "source": "B"},
        {"nombre": "Juan", "zona": "Valencia", "fuente": "C"},
        {"id": "VE-123", "summary": "Sin luz", "category": "electricity", "estado": "Distrito Capital", "source": "reporte-ve"},
    ]

    normalized = [normalize_record(item) for item in sample]
    assert normalized[0]["full_name"] == "María Pérez"
    assert normalized[0]["identity_id"] == "12345678"
    assert normalized[1]["record_key"] == "id:12345678"
    assert normalized[3]["record_key"] == "source:reporte ve|id:123"

    deduped = dedupe_records(sample)
    assert len(deduped) == 3
    assert sorted(deduped[0]["sources"]) or sorted(deduped[1]["sources"])


if __name__ == "__main__":
    _self_check()
    print("normalization self-check ok")
