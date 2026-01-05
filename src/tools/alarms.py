"""Alarm and alert management MCP tools."""

from typing import Any

from ..api import UniFiClient
from ..config import Settings
from ..utils import (
    ValidationError,
    get_logger,
    log_audit,
    validate_confirmation,
    validate_site_id,
)


VALID_SCOPES = {"sites", "devices", "clients"}


async def list_alarms(
    site_id: str,
    settings: Settings,
    severity: str | None = None,
    status: str | None = None,
    limit: int | None = None,
) -> dict[str, Any]:
    """List alarms for a site.

    Args:
        site_id: Site identifier
        settings: Application settings
        severity: Filter by severity (critical, warning, info)
        status: Filter by status (active, acknowledged, resolved)
        limit: Maximum number of alarms to return

    Returns:
        Dictionary with list of alarms
    """
    site_id = validate_site_id(site_id)
    logger = get_logger(__name__, settings.log_level)

    async with UniFiClient(settings) as client:
        await client.authenticate()

        response = await client.get("/api/v2/alarms/network")

        if isinstance(response, list):
            alarms = response
        elif isinstance(response, dict):
            alarms = response.get("data", response.get("alarms", []))
        else:
            alarms = []

        if severity:
            alarms = [a for a in alarms if a.get("severity") == severity]

        if status:
            alarms = [a for a in alarms if a.get("status") == status]

        if limit and limit > 0:
            alarms = alarms[:limit]

        logger.info(f"Retrieved {len(alarms)} alarms for site '{site_id}'")

        return {
            "site_id": site_id,
            "total": len(alarms),
            "alarms": alarms,
        }


async def get_alarm_manifest(
    settings: Settings,
) -> dict[str, Any]:
    """Get the alarm type manifest.

    Args:
        settings: Application settings

    Returns:
        Dictionary with alarm type definitions
    """
    logger = get_logger(__name__, settings.log_level)

    async with UniFiClient(settings) as client:
        await client.authenticate()

        response = await client.get("/api/v2/alarms/network/manifest")

        if isinstance(response, dict):
            result = response
        else:
            result = {"alarms": response if isinstance(response, list) else []}

        if "alarms" not in result:
            result["alarms"] = []

        logger.info(f"Retrieved alarm manifest with {len(result['alarms'])} definitions")

        return result


async def get_alarm_settings(
    site_id: str,
    settings: Settings,
    scope: str = "sites",
) -> dict[str, Any]:
    """Get alarm settings for a specific scope.

    Args:
        site_id: Site identifier
        settings: Application settings
        scope: Alarm scope (sites, devices, clients)

    Returns:
        Dictionary with alarm settings
    """
    site_id = validate_site_id(site_id)
    logger = get_logger(__name__, settings.log_level)

    if scope not in VALID_SCOPES:
        raise ValidationError(f"Invalid scope '{scope}'. Must be one of: {VALID_SCOPES}")

    async with UniFiClient(settings) as client:
        await client.authenticate()

        response = await client.get(f"/v2/api/alarm-manager/scope/{scope}")

        if isinstance(response, dict):
            result = response
        else:
            result = {"scope": scope, "data": response}

        logger.info(f"Retrieved alarm settings for scope '{scope}'")

        return result


async def acknowledge_alarm(
    site_id: str,
    settings: Settings,
    alarm_id: str,
    note: str | None = None,
    confirm: bool = False,
    dry_run: bool = False,
) -> dict[str, Any]:
    """Acknowledge an alarm.

    Args:
        site_id: Site identifier
        settings: Application settings
        alarm_id: Alarm ID to acknowledge
        note: Optional acknowledgement note
        confirm: Confirmation flag (must be True to execute)
        dry_run: If True, validate but don't acknowledge

    Returns:
        Acknowledgement result
    """
    site_id = validate_site_id(site_id)
    validate_confirmation(confirm, "acknowledge_alarm")
    logger = get_logger(__name__, settings.log_level)

    parameters = {
        "site_id": site_id,
        "alarm_id": alarm_id,
        "note": note,
    }

    if dry_run:
        logger.info(f"DRY RUN: Would acknowledge alarm '{alarm_id}'")
        log_audit(
            operation="acknowledge_alarm",
            parameters=parameters,
            result="dry_run",
            site_id=site_id,
            dry_run=True,
        )
        return {"dry_run": True, "would_acknowledge": alarm_id}

    async with UniFiClient(settings) as client:
        await client.authenticate()

        payload = {"alarmId": alarm_id, "acknowledged": True}
        if note:
            payload["note"] = note

        response = await client.post("/api/v2/alarms/network/acknowledge", json_data=payload)

        logger.info(f"Acknowledged alarm '{alarm_id}'")
        log_audit(
            operation="acknowledge_alarm",
            parameters=parameters,
            result="success",
            site_id=site_id,
        )

        return response if isinstance(response, dict) else {"success": True}


async def get_alarm_summary(
    site_id: str,
    settings: Settings,
) -> dict[str, Any]:
    """Get aggregated alarm summary for a site.

    Args:
        site_id: Site identifier
        settings: Application settings

    Returns:
        Dictionary with alarm summary statistics
    """
    site_id = validate_site_id(site_id)
    logger = get_logger(__name__, settings.log_level)

    async with UniFiClient(settings) as client:
        await client.authenticate()

        response = await client.get("/api/v2/alarms/network")

        if isinstance(response, list):
            alarms = response
        elif isinstance(response, dict):
            alarms = response.get("data", response.get("alarms", []))
        else:
            alarms = []

    total = len(alarms)
    critical = sum(1 for a in alarms if a.get("severity") == "critical")
    warning = sum(1 for a in alarms if a.get("severity") == "warning")
    info = sum(1 for a in alarms if a.get("severity") == "info")
    active = sum(1 for a in alarms if a.get("status") == "active")
    acknowledged = sum(
        1 for a in alarms if a.get("acknowledged") or a.get("status") == "acknowledged"
    )
    device_alarms = sum(1 for a in alarms if a.get("deviceMac"))
    client_alarms = sum(1 for a in alarms if a.get("clientMac"))

    logger.info(f"Generated alarm summary for site '{site_id}'")

    return {
        "site_id": site_id,
        "total_alarms": total,
        "critical_alarms": critical,
        "warning_alarms": warning,
        "info_alarms": info,
        "active_alarms": active,
        "acknowledged_alarms": acknowledged,
        "device_alarms": device_alarms,
        "client_alarms": client_alarms,
    }
