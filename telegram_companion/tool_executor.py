import json
import logging
from typing import Any

from models import ToolCall
import shadowbroker_client as sb

logger = logging.getLogger(__name__)


async def execute(tool_call: ToolCall) -> str:
    name = tool_call.name
    args = tool_call.arguments
    try:
        result = await _dispatch(name, args)
        return json.dumps(result, default=str, ensure_ascii=False)[:4000]
    except Exception as exc:
        logger.exception("Tool %s failed", name)
        return json.dumps({"error": str(exc)}, ensure_ascii=False)


async def _dispatch(name: str, args: dict[str, Any]) -> Any:
    match name:
        case "region_dossier":
            return await sb.region_dossier(float(args["lat"]), float(args["lng"]))
        case "geocode_search":
            return await sb.geocode_search(str(args["query"]))
        case "shodan_search":
            return await sb.shodan_search(str(args["query"]), int(args.get("page", 1)))
        case "shodan_host":
            return await sb.shodan_host(str(args["ip"]))
        case "news_near":
            return await sb.ai_intel_news_near(
                float(args["lat"]), float(args["lng"]), int(args.get("radius", 50))
            )
        case "ai_intel_status":
            return await sb.ai_intel_status()
        case "feed_health":
            return await sb.feed_health()
        case "uw_congress":
            return await sb.uw_congress()
        case "uw_darkpool":
            return await sb.uw_darkpool()
        case _:
            raise ValueError(f"Unknown tool: {name}")