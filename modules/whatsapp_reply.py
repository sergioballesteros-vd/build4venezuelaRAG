from __future__ import annotations

from typing import Any


def extract_inbound_text(payload: Any) -> str:
    if isinstance(payload, dict):
        for key in ("text", "body", "message", "query"):
            value = payload.get(key)
            if isinstance(value, str) and value.strip():
                return value.strip()

        entries = payload.get("entry")
        if isinstance(entries, list):
            for entry in entries:
                changes = entry.get("changes") if isinstance(entry, dict) else None
                if not isinstance(changes, list):
                    continue
                for change in changes:
                    value = change.get("value") if isinstance(change, dict) else None
                    messages = value.get("messages") if isinstance(value, dict) else None
                    if not isinstance(messages, list):
                        continue
                    for message in messages:
                        if not isinstance(message, dict):
                            continue
                        text = message.get("text")
                        if isinstance(text, dict):
                            body = text.get("body")
                            if isinstance(body, str) and body.strip():
                                return body.strip()
                        body = message.get("body")
                        if isinstance(body, str) and body.strip():
                            return body.strip()
    return ""


def _format_location(row: dict[str, Any]) -> str:
    parts = [row.get("estado"), row.get("municipio"), row.get("parroquia")]
    return ", ".join(part for part in parts if isinstance(part, str) and part.strip())


def format_whatsapp_reply(query: str, results: list[dict[str, Any]], limit: int = 5) -> str:
    clean_query = query.strip()
    if not results:
        return (
            f"No encontré coincidencias para '{clean_query}'.\n"
            "Prueba con nombre, cédula, estado, categoría o fuente."
        )

    lines = [f"Encontré {len(results)} coincidencia(s) para '{clean_query}':"]
    for index, row in enumerate(results[:limit], start=1):
        summary = str(row.get("summary") or row.get("full_name") or row.get("record_key") or "").strip()
        location = _format_location(row)
        category = str(row.get("category") or "").strip()
        severity = str(row.get("severity") or "").strip()
        source = str(row.get("source") or "").strip()

        details = " | ".join(
            part
            for part in (
                location or None,
                category or None,
                severity or None,
                source or None,
            )
            if part
        )
        lines.append(f"{index}. {summary}" + (f" ({details})" if details else ""))

    if len(results) > limit:
        lines.append(f"Mostrando {limit} de {len(results)}.")
    return "\n".join(lines)


def _self_check() -> None:
    payload = {
        "entry": [
            {
                "changes": [
                    {
                        "value": {
                            "messages": [
                                {"text": {"body": "   agua en la guaira   "}},
                            ]
                        }
                    }
                ]
            }
        ]
    }
    assert extract_inbound_text(payload) == "agua en la guaira"
    assert extract_inbound_text({"text": "hola"}) == "hola"

    reply = format_whatsapp_reply(
        "agua",
        [
            {
                "summary": "Falta agua",
                "estado": "La Guaira",
                "municipio": "Vargas",
                "parroquia": "Maiquetía",
                "category": "water",
                "severity": "high",
                "source": "reporte-ve",
            }
        ],
    )
    assert "Encontré 1 coincidencia(s)" in reply
    assert "Falta agua" in reply


if __name__ == "__main__":
    _self_check()
    print("whatsapp reply self-check ok")
