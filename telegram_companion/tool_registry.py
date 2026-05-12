TOOLS = [
    {
        "type": "function",
        "function": {
            "name": "region_dossier",
            "description": "Get a regional intelligence dossier for a latitude/longitude — includes news, conflicts, weather, infrastructure, and threat assessment",
            "parameters": {
                "type": "object",
                "required": ["lat", "lng"],
                "properties": {
                    "lat": {"type": "number", "description": "Latitude (-90 to 90)"},
                    "lng": {"type": "number", "description": "Longitude (-180 to 180)"},
                },
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "geocode_search",
            "description": "Search for a location by name — returns coordinates and place details",
            "parameters": {
                "type": "object",
                "required": ["query"],
                "properties": {
                    "query": {"type": "string", "description": "Place name to search for"},
                },
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "shodan_search",
            "description": "Search Shodan for internet-facing devices — requires operator access",
            "parameters": {
                "type": "object",
                "required": ["query"],
                "properties": {
                    "query": {"type": "string", "description": "Shodan search query (e.g. 'port:22 country:US')"},
                },
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "shodan_host",
            "description": "Look up a specific IP address on Shodan — returns open ports, services, and vulnerabilities",
            "parameters": {
                "type": "object",
                "required": ["ip"],
                "properties": {
                    "ip": {"type": "string", "description": "IP address to look up"},
                },
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "news_near",
            "description": "Get news events near a geographic location — uses GDELT and RSS feeds",
            "parameters": {
                "type": "object",
                "required": ["lat", "lng"],
                "properties": {
                    "lat": {"type": "number", "description": "Latitude"},
                    "lng": {"type": "number", "description": "Longitude"},
                    "radius": {"type": "integer", "description": "Radius in miles (default 50)"},
                },
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "ai_intel_status",
            "description": "Get the current AI Intel subsystem status — pin counts, capabilities, and health",
            "parameters": {"type": "object", "required": [], "properties": {}},
        },
    },
    {
        "type": "function",
        "function": {
            "name": "feed_health",
            "description": "Get the health status of all Shadowbroker data feeds — shows which sources are live or down",
            "parameters": {"type": "object", "required": [], "properties": {}},
        },
    },
    {
        "type": "function",
        "function": {
            "name": "uw_congress",
            "description": "Get recent US congressional stock trades from Unusual Whales — tracks politician trading activity",
            "parameters": {"type": "object", "required": [], "properties": {}},
        },
    },
    {
        "type": "function",
        "function": {
            "name": "uw_darkpool",
            "description": "Get recent dark pool (off-exchange) trading activity from Unusual Whales",
            "parameters": {"type": "object", "required": [], "properties": {}},
        },
    },
]