import json
import logging
from typing import AsyncIterator

import httpx

from config import get_settings
from models import ChatMessage, OllamaResponse, ToolCall

logger = logging.getLogger(__name__)
_settings = get_settings()


def _auth_headers() -> dict[str, str]:
    h = {}
    if _settings.ollama_api_key:
        h["Authorization"] = f"Bearer {_settings.ollama_api_key}"
    return h


def _build_chat_payload(messages: list[ChatMessage], tools: list[dict] | None = None) -> dict:
    payload: dict = {
        "model": _settings.ollama_model,
        "messages": [m.model_dump() for m in messages],
        "stream": False,
    }
    if tools:
        payload["tools"] = tools
    return payload


async def chat(
    messages: list[ChatMessage],
    tools: list[dict] | None = None,
    model_override: str | None = None,
) -> OllamaResponse:
    payload = _build_chat_payload(messages, tools)
    if model_override:
        payload["model"] = model_override
    async with httpx.AsyncClient(timeout=_settings.request_timeout) as client:
        resp = await client.post(
            f"{_settings.ollama_base_url}/api/chat",
            json=payload,
            headers=_auth_headers(),
        )
        resp.raise_for_status()
        data = resp.json()

    content = data.get("message", {}).get("content", "")
    tool_calls = []
    for tc in data.get("message", {}).get("tool_calls", []):
        fn = tc.get("function", {})
        tool_calls.append(ToolCall(name=fn.get("name", ""), arguments=fn.get("arguments", {})))
    return OllamaResponse(
        content=content,
        tool_calls=tool_calls,
        model=data.get("model", ""),
        done=data.get("done", True),
    )


async def list_models() -> list[str]:
    async with httpx.AsyncClient(timeout=10.0) as client:
        resp = await client.get(f"{_settings.ollama_base_url}/api/tags", headers=_auth_headers())
        resp.raise_for_status()
        return [m["name"] for m in resp.json().get("models", [])]


async def is_available() -> bool:
    try:
        async with httpx.AsyncClient(timeout=5.0) as client:
            resp = await client.get(f"{_settings.ollama_base_url}/api/version", headers=_auth_headers())
            return resp.status_code == 200
    except Exception:
        return False