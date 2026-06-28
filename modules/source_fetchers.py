from __future__ import annotations

import json
from typing import Any
from urllib.request import Request, urlopen


def fetch_json_payload(url: str, timeout_seconds: int = 20) -> Any:
    request = Request(url, headers={"User-Agent": "build4venezuelaRAG/0.1"})
    with urlopen(request, timeout=timeout_seconds) as response:
        raw = response.read().decode("utf-8")
    return json.loads(raw)


def extract_records(payload: Any) -> list[dict[str, Any]]:
    if isinstance(payload, list):
        return [item for item in payload if isinstance(item, dict)]
    if isinstance(payload, dict):
        for key in ("records", "data", "items", "results"):
            value = payload.get(key)
            if isinstance(value, list):
                return [item for item in value if isinstance(item, dict)]
        return [payload]
    return []


def _self_check() -> None:
    assert extract_records([{"a": 1}, {"b": 2}]) == [{"a": 1}, {"b": 2}]
    assert extract_records({"records": [{"a": 1}]}) == [{"a": 1}]
    assert extract_records({"a": 1}) == [{"a": 1}]


if __name__ == "__main__":
    _self_check()
    print("source fetchers self-check ok")
