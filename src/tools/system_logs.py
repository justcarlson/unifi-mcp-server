"""System log tools for UniFi MCP Server."""

from typing import Any

from ..api.client import UniFiClient
from ..config import Settings
from ..models.system_log import (
    SystemLogCountResponse,
    SystemLogEntry,
    SystemLogSettings,
)
from ..utils import get_logger

logger = get_logger(__name__)


async def list_system_logs(
    site_id: str,
    settings: Settings,
    category: str | None = None,
    subcategory: str | None = None,
    severity: str | None = None,
    event: str | None = None,
    time_range: str | None = None,
    limit: int | None = None,
    offset: int | None = None,
) -> list[dict[str, Any]]:
    """Retrieve system log entries with optional filtering.

    Args:
        site_id: Site identifier
        settings: Application settings
        category: Filter by category (SECURITY, SYSTEM, MONITORING, INTERNET, POWER)
        subcategory: Filter by subcategory (e.g., SECURITY_FIREWALL, MONITORING_WIFI)
        severity: Filter by severity (LOW, MEDIUM, HIGH, CRITICAL)
        event: Filter by event type (e.g., BLOCKED_BY_FIREWALL)
        time_range: Time range for logs (e.g., 24h, 7d, 30d)
        limit: Maximum number of entries to return
        offset: Number of entries to skip for pagination

    Returns:
        List of system log entries
    """
    async with UniFiClient(settings) as client:
        logger.info(f"Retrieving system logs for site {site_id}")

        if not client.is_authenticated:
            await client.authenticate()

        params: dict[str, Any] = {}
        if category:
            params["category"] = category
        if subcategory:
            params["subcategory"] = subcategory
        if severity:
            params["severity"] = severity
        if event:
            params["event"] = event
        if time_range:
            params["timeRange"] = time_range
        if limit is not None:
            params["limit"] = limit
        if offset is not None:
            params["offset"] = offset

        try:
            response = await client.get(
                f"/proxy/network/v2/api/site/{site_id}/system-log/all",
                params=params,
            )
            data = response.get("data", []) if isinstance(response, dict) else []
        except Exception as e:
            logger.warning(f"System logs endpoint not available: {e}")
            return []

        return [SystemLogEntry(**entry).model_dump() for entry in data]


async def get_system_log_counts(
    site_id: str,
    settings: Settings,
    time_range: str | None = None,
) -> dict[str, Any]:
    """Get event counts by category and subcategory.

    Args:
        site_id: Site identifier
        settings: Application settings
        time_range: Time range for counts (e.g., 24h, 7d, 30d)

    Returns:
        Dictionary with events and subcategories count arrays
    """
    async with UniFiClient(settings) as client:
        logger.info(f"Retrieving system log counts for site {site_id}")

        if not client.is_authenticated:
            await client.authenticate()

        params: dict[str, Any] = {}
        if time_range:
            params["timeRange"] = time_range

        try:
            response = await client.get(
                f"/proxy/network/v2/api/site/{site_id}/system-log/count",
                params=params,
            )
            data = response if isinstance(response, dict) else {}
        except Exception as e:
            logger.warning(f"System log counts endpoint not available: {e}")
            return {"events": [], "subcategories": []}

        return SystemLogCountResponse(**data).model_dump()


async def get_system_log_settings(
    site_id: str,
    settings: Settings,
) -> dict[str, Any]:
    """Retrieve system log alert settings and notification preferences.

    Args:
        site_id: Site identifier
        settings: Application settings

    Returns:
        Dictionary with alert_event_settings and setting_preference
    """
    async with UniFiClient(settings) as client:
        logger.info(f"Retrieving system log settings for site {site_id}")

        if not client.is_authenticated:
            await client.authenticate()

        try:
            response = await client.get(f"/proxy/network/v2/api/site/{site_id}/system-log/setting")
            data = response if isinstance(response, dict) else {}
        except Exception as e:
            logger.warning(f"System log settings endpoint not available: {e}")
            return {"alert_event_settings": {}, "setting_preference": "OFF"}

        return SystemLogSettings(**data).model_dump()


async def search_system_logs(
    site_id: str,
    settings: Settings,
    query: str,
    limit: int | None = None,
    time_range: str | None = None,
) -> list[dict[str, Any]]:
    """Search system logs by keyword, IP, MAC, or client name.

    Performs client-side filtering on log entries to match the query
    against parameter values (IPs, MACs, hostnames, names).

    Args:
        site_id: Site identifier
        settings: Application settings
        query: Search query (IP address, MAC address, or client name)
        limit: Maximum number of results to return
        time_range: Time range for search (e.g., 24h, 7d, 30d)

    Returns:
        List of matching system log entries
    """
    async with UniFiClient(settings) as client:
        logger.info(f"Searching system logs for site {site_id} with query: {query}")

        if not client.is_authenticated:
            await client.authenticate()

        params: dict[str, Any] = {}
        if time_range:
            params["timeRange"] = time_range
        if limit is not None:
            params["limit"] = limit

        try:
            response = await client.get(
                f"/proxy/network/v2/api/site/{site_id}/system-log/all",
                params=params,
            )
            data = response.get("data", []) if isinstance(response, dict) else []
        except Exception as e:
            logger.warning(f"System logs search failed: {e}")
            return []

        query_lower = query.lower()
        results = []

        for entry in data:
            entry_obj = SystemLogEntry(**entry)
            match_found = False

            for param in entry_obj.parameters.values():
                if param.id and query_lower in param.id.lower():
                    match_found = True
                    break
                if param.name and query_lower in param.name.lower():
                    match_found = True
                    break
                if param.ip and query_lower in param.ip.lower():
                    match_found = True
                    break
                if param.hostname and query_lower in param.hostname.lower():
                    match_found = True
                    break

            if match_found:
                results.append(entry_obj.model_dump())

        return results
