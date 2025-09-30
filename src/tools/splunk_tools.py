import os
from typing import Any, Dict, List, Optional

# This is the crucial import that links your tools to your server instance
from core.server import mcp

from mcp.server.fastmcp import Context

# NOTE: You must create these helper files and place them in your project,
# for example in the 'src/core/' directory.
# --- CORRECTED IMPORTS ---
# Import from the 'core' package where these files reside.
from core.splunk_client import SplunkAPIError, SplunkClient
from core.guardrails import validate_spl_query, sanitize_output
from core.helpers import (format_events_as_csv, format_events_as_markdown,
                     format_events_as_summary)

# --- END OF CORRECTIONS ---
# Helper function to get config and an initialized Splunk client
# This avoids repeating code in every tool.
def _get_splunk_config() -> dict:
    """Reads all Splunk-related environment variables."""
    return {
        "splunk_host": os.getenv("SPLUNK_HOST"),
        "splunk_port": int(os.getenv("SPLUNK_PORT", "8089")),
        "splunk_username": os.getenv("SPLUNK_USERNAME"),
        "splunk_password": os.getenv("SPLUNK_PASSWORD"),
        "splunk_token": os.getenv("SPLUNK_TOKEN"),
        "verify_ssl": os.getenv("VERIFY_SSL", "false").lower() == "true",
    }

@mcp.tool()
async def search_oneshot(ctx: Context, query: str, earliest_time: str = "-24h", latest_time: str = "now", max_count: int = 1000) -> Dict[str, Any]:
    """
    Runs a non-streaming search query against Splunk and returns the results.

    Args:
        query: The Splunk search query (e.g., "index=_internal | head 10").
        earliest_time: The earliest time for the search window (e.g., "-1h", "-7d").
        latest_time: The latest time for the search window (e.g., "now").
        max_count: The maximum number of events to return.
    """
    try:
        config = _get_splunk_config()
        async with SplunkClient(config) as client:
            events = await client.search_oneshot(query, earliest_time, latest_time, max_count)

        return {
            "query": query,
            "status": "success",
            "event_count": len(events),
            "events": events
        }
    except SplunkAPIError as e:
        return {"status": "error", "message": str(e), "details": e.details}
    except Exception as e:
        return {"status": "error", "message": f"An unexpected error occurred: {str(e)}"}

@mcp.tool()
async def get_indexes(ctx: Context) -> Dict[str, Any]:
    """
    Gets a list of all available Splunk indexes and their properties.
    """
    try:
        config = _get_splunk_config()
        async with SplunkClient(config) as client:
            indexes = await client.get_indexes()
        
        return {"status": "success", "count": len(indexes), "indexes": indexes}
    except SplunkAPIError as e:
        return {"status": "error", "message": str(e), "details": e.details}
    except Exception as e:
        return {"status": "error", "message": f"An unexpected error occurred: {str(e)}"}

@mcp.tool()
async def get_saved_searches(ctx: Context) -> Dict[str, Any]:
    """
    Gets a list of all saved searches available in Splunk.
    """
    try:
        config = _get_splunk_config()
        async with SplunkClient(config) as client:
            saved_searches = await client.get_saved_searches()
        
        return {"status": "success", "count": len(saved_searches), "saved_searches": saved_searches}
    except SplunkAPIError as e:
        return {"status": "error", "message": str(e), "details": e.details}
    except Exception as e:
        return {"status": "error", "message": f"An unexpected error occurred: {str(e)}"}