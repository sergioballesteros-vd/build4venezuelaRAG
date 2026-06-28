from __future__ import annotations

import json
import os
from typing import Any

from fastapi import APIRouter, HTTPException, Request, status
from fastapi.responses import JSONResponse, PlainTextResponse

from api.reports.controller import ReportController
from modules.whatsapp_reply import extract_inbound_text, format_whatsapp_reply

router = APIRouter()


@router.get("/webhook")
async def verify_webhook(request: Request) -> PlainTextResponse:
    params = request.query_params
    mode = params.get("hub.mode")
    token = params.get("hub.verify_token")
    challenge = params.get("hub.challenge")
    expected_token = os.getenv("WHATSAPP_VERIFY_TOKEN", "").strip()

    if mode != "subscribe" or not challenge:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Forbidden")

    if expected_token and token != expected_token:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Invalid verify token")

    return PlainTextResponse(challenge)


@router.post("/webhook")
async def whatsapp_webhook(request: Request) -> Any:
    content_type = request.headers.get("content-type", "")
    payload: Any

    if "application/json" in content_type:
        try:
            payload = await request.json()
        except Exception as exc:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Bad JSON") from exc
    elif "application/x-www-form-urlencoded" in content_type or "multipart/form-data" in content_type:
        form = await request.form()
        payload = dict(form)
    else:
        raw = await request.body()
        try:
            payload = json.loads(raw.decode("utf-8"))
        except Exception:
            payload = {"body": raw.decode("utf-8", errors="ignore")}

    query = extract_inbound_text(payload)
    if not query:
        return JSONResponse({"status": "ignored", "reason": "empty_message"}, status_code=status.HTTP_200_OK)

    results = await ReportController.search_records(query, limit=5)
    reply = format_whatsapp_reply(query, results, limit=5)

    return JSONResponse(
        {
            "status": "ok",
            "query": query,
            "reply": reply,
            "count": len(results),
            "results": results,
        },
        status_code=status.HTTP_200_OK,
    )
