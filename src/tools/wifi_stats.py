"""WiFi statistics and connectivity monitoring MCP tools."""

import time
from typing import Any

from ..api import UniFiClient
from ..config import Settings
from ..utils import get_logger, validate_site_id


def _parse_time_range(time_range: str) -> tuple[int, int]:
    """Convert time range string to start/end timestamps in milliseconds."""
    now = int(time.time() * 1000)

    multipliers = {
        "h": 3600 * 1000,
        "d": 86400 * 1000,
        "w": 604800 * 1000,
    }

    unit = time_range[-1].lower()
    try:
        value = int(time_range[:-1])
    except ValueError:
        value = 24
        unit = "h"

    duration = value * multipliers.get(unit, 3600 * 1000)
    return now - duration, now


async def get_wifi_ap_stats(
    site_id: str,
    settings: Settings,
    ap_mac: str | None = None,
    time_range: str = "24h",
) -> dict[str, Any]:
    """Get WiFi statistics for access points.

    Args:
        site_id: Site identifier
        settings: Application settings
        ap_mac: Optional specific AP MAC address to filter
        time_range: Time range for stats (1h, 24h, 7d, etc.)

    Returns:
        Dictionary with AP statistics
    """
    site_id = validate_site_id(site_id)
    logger = get_logger(__name__, settings.log_level)

    start_ts, end_ts = _parse_time_range(time_range)

    async with UniFiClient(settings) as client:
        await client.authenticate()

        endpoint = f"/v2/api/site/{site_id}/wifi-stats/aps?start={start_ts}&end={end_ts}"
        if ap_mac:
            endpoint += f"&apMac={ap_mac}"

        response = await client.get(endpoint)
        aps_data = response if isinstance(response, list) else response.get("data", response)

        if isinstance(aps_data, dict) and "aps" in aps_data:
            aps_data = aps_data["aps"]

        if not isinstance(aps_data, list):
            aps_data = [aps_data] if aps_data else []

        logger.info(f"Retrieved WiFi stats for {len(aps_data)} APs in site '{site_id}'")

        return {
            "site_id": site_id,
            "time_range": time_range,
            "aps": aps_data,
        }


async def get_wifi_connectivity_metrics(
    site_id: str,
    settings: Settings,
    ap_mac: str | None = None,
    client_mac: str | None = None,
    radio_band: str = "all",
    time_range: str = "24h",
) -> dict[str, Any]:
    """Get WiFi connectivity health metrics.

    Args:
        site_id: Site identifier
        settings: Application settings
        ap_mac: Optional AP MAC to filter
        client_mac: Optional client MAC to filter
        radio_band: Radio band filter (2g, 5g, 6g, all)
        time_range: Time range for metrics

    Returns:
        Dictionary with connectivity metrics
    """
    site_id = validate_site_id(site_id)
    logger = get_logger(__name__, settings.log_level)

    start_ts, end_ts = _parse_time_range(time_range)

    async with UniFiClient(settings) as client:
        await client.authenticate()

        endpoint = f"/v2/api/site/{site_id}/wifi-connectivity?start={start_ts}&end={end_ts}"
        endpoint += f"&apMac={ap_mac or 'all'}"
        endpoint += f"&clientMac={client_mac or 'all'}"
        endpoint += f"&radioBand={radio_band}"

        response = await client.get(endpoint)

        if isinstance(response, dict):
            result = response
        else:
            result = {"aps": response if isinstance(response, list) else []}

        if "aps" not in result:
            result["aps"] = []

        logger.info(f"Retrieved WiFi connectivity metrics for site '{site_id}'")

        return result


async def list_wifi_clients_by_ap(
    site_id: str,
    settings: Settings,
    ap_mac: str,
) -> dict[str, Any]:
    """List wireless clients connected to a specific access point.

    Args:
        site_id: Site identifier
        settings: Application settings
        ap_mac: AP MAC address to filter clients

    Returns:
        Dictionary with list of connected clients
    """
    site_id = validate_site_id(site_id)
    logger = get_logger(__name__, settings.log_level)

    async with UniFiClient(settings) as client:
        await client.authenticate()

        response = await client.get(f"/ea/sites/{site_id}/sta")
        all_clients = response.get("data", []) if isinstance(response, dict) else response

        ap_clients = [
            c for c in all_clients if c.get("apMac") == ap_mac or c.get("ap_mac") == ap_mac
        ]

        logger.info(f"Found {len(ap_clients)} clients on AP '{ap_mac}' in site '{site_id}'")

        return {
            "site_id": site_id,
            "ap_mac": ap_mac,
            "client_count": len(ap_clients),
            "clients": ap_clients,
        }


async def get_wifi_stats_details(
    site_id: str,
    settings: Settings,
    ap_mac: str | None = None,
    time_range: str = "24h",
) -> dict[str, Any]:
    """Get detailed WiFi statistics with time-series data.

    Args:
        site_id: Site identifier
        settings: Application settings
        ap_mac: Optional AP MAC to filter
        time_range: Time range for stats

    Returns:
        Dictionary with detailed statistics
    """
    site_id = validate_site_id(site_id)
    logger = get_logger(__name__, settings.log_level)

    start_ts, end_ts = _parse_time_range(time_range)

    async with UniFiClient(settings) as client:
        await client.authenticate()

        endpoint = f"/v2/api/site/{site_id}/wifi-stats/details?start={start_ts}&end={end_ts}"
        if ap_mac:
            endpoint += f"&apMac={ap_mac}"
        else:
            endpoint += "&apMac=all"

        response = await client.get(endpoint)

        if isinstance(response, list):
            details = response
        elif isinstance(response, dict):
            details = response.get("details", response.get("data", []))
        else:
            details = []

        logger.info(f"Retrieved {len(details)} WiFi detail entries for site '{site_id}'")

        return {
            "site_id": site_id,
            "time_range": time_range,
            "ap_mac": ap_mac,
            "details": details,
        }


async def get_wifi_health_summary(
    site_id: str,
    settings: Settings,
    time_range: str = "24h",
) -> dict[str, Any]:
    """Get aggregated WiFi health summary for a site.

    Args:
        site_id: Site identifier
        settings: Application settings
        time_range: Time range for health calculation

    Returns:
        Dictionary with health summary metrics
    """
    site_id = validate_site_id(site_id)
    logger = get_logger(__name__, settings.log_level)

    start_ts, end_ts = _parse_time_range(time_range)

    async with UniFiClient(settings) as client:
        await client.authenticate()

        ap_stats = await client.get(
            f"/v2/api/site/{site_id}/wifi-stats/aps?start={start_ts}&end={end_ts}"
        )
        connectivity = await client.get(
            f"/v2/api/site/{site_id}/wifi-connectivity?start={start_ts}&end={end_ts}&apMac=all&clientMac=all&radioBand=all"
        )

    if isinstance(ap_stats, list):
        aps = ap_stats
    elif isinstance(ap_stats, dict):
        aps = ap_stats.get("aps", ap_stats.get("data", []))
    else:
        aps = []

    if isinstance(connectivity, dict):
        success_rate = connectivity.get("overallSuccessRate", connectivity.get("avgSuccessRate"))
    else:
        success_rate = None

    total_aps = len(aps)
    total_clients = sum(ap.get("totalClients", 0) for ap in aps)

    clients_2g = 0
    clients_5g = 0
    clients_6g = 0
    satisfaction_sum = 0
    satisfaction_count = 0

    for ap in aps:
        radios = ap.get("radios", [])
        for radio in radios:
            band = radio.get("radio", "")
            client_count = radio.get("clientCount", 0)
            satisfaction = radio.get("satisfaction")

            if band == "2g":
                clients_2g += client_count
            elif band == "5g":
                clients_5g += client_count
            elif band == "6g":
                clients_6g += client_count

            if satisfaction is not None:
                satisfaction_sum += satisfaction
                satisfaction_count += 1

    avg_satisfaction = satisfaction_sum / satisfaction_count if satisfaction_count > 0 else None

    if avg_satisfaction is None:
        status = "unknown"
    elif avg_satisfaction >= 90:
        status = "excellent"
    elif avg_satisfaction >= 75:
        status = "good"
    elif avg_satisfaction >= 50:
        status = "fair"
    else:
        status = "poor"

    logger.info(f"Generated WiFi health summary for site '{site_id}'")

    return {
        "site_id": site_id,
        "time_range": time_range,
        "total_aps": total_aps,
        "online_aps": total_aps,
        "total_clients": total_clients,
        "clients_2g": clients_2g,
        "clients_5g": clients_5g,
        "clients_6g": clients_6g,
        "avg_satisfaction": avg_satisfaction,
        "avg_success_rate": success_rate,
        "status": status,
    }
