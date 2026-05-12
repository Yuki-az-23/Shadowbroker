import logging
from typing import Any

import httpx

from config import get_settings

logger = logging.getLogger(__name__)
_settings = get_settings()


def _headers() -> dict[str, str]:
    h = {"Accept": "application/json"}
    if _settings.admin_key:
        h["X-Admin-Key"] = _settings.admin_key
    return h


async def _get(path: str, params: dict | None = None) -> dict[str, Any]:
    async with httpx.AsyncClient(timeout=30.0) as client:
        resp = await client.get(
            f"{_settings.shadowbroker_url}{path}",
            headers=_headers(),
            params=params,
        )
        resp.raise_for_status()
        return resp.json()


async def _post(path: str, body: dict | None = None) -> dict[str, Any]:
    async with httpx.AsyncClient(timeout=30.0) as client:
        resp = await client.post(
            f"{_settings.shadowbroker_url}{path}",
            headers={**_headers(), "Content-Type": "application/json"},
            json=body,
        )
        resp.raise_for_status()
        return resp.json()


async def health() -> dict[str, Any]:
    return await _get("/api/health")


async def region_dossier(lat: float, lng: float) -> dict[str, Any]:
    return await _get("/api/region-dossier", {"lat": lat, "lng": lng})


async def geocode_search(q: str, limit: int = 5) -> dict[str, Any]:
    return await _get("/api/geocode/search", {"q": q, "limit": limit})


async def geocode_reverse(lat: float, lng: float) -> dict[str, Any]:
    return await _get("/api/geocode/reverse", {"lat": lat, "lng": lng})


async def ai_intel_status() -> dict[str, Any]:
    return await _get("/api/ai-intel/status")


async def ai_intel_pins(layer_id: str = "") -> dict[str, Any]:
    params = {}
    if layer_id:
        params["layer_id"] = layer_id
    return await _get("/api/ai-intel/pins", params)


async def ai_intel_news_near(lat: float, lng: float, radius: int = 50) -> dict[str, Any]:
    return await _get("/api/ai-intel/news-near", {"lat": lat, "lng": lng, "radius": radius})


async def shodan_search(query: str, page: int = 1) -> dict[str, Any]:
    return await _post("/api/tools/shodan/search", {"query": query, "page": page})


async def shodan_host(ip: str) -> dict[str, Any]:
    return await _post("/api/tools/shodan/host", {"ip": ip})


async def uw_congress() -> dict[str, Any]:
    return await _post("/api/tools/uw/congress")


async def uw_darkpool() -> dict[str, Any]:
    return await _post("/api/tools/uw/darkpool")


async def feed_health() -> dict[str, Any]:
    return await _get("/api/feed-health")


async def is_available() -> bool:
    try:
        await health()
        return True
    except Exception:
        return False