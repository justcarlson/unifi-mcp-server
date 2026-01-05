"""Static DNS management tools for UniFi MCP Server."""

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


async def list_static_dns_entries(
    site_id: str,
    settings: Settings,
    limit: int | None = None,
    offset: int | None = None,
) -> dict[str, Any]:
    site_id = validate_site_id(site_id)
    logger = get_logger(__name__, settings.log_level)

    async with UniFiClient(settings) as client:
        await client.authenticate()

        response = await client.get(f"/proxy/network/v2/api/site/{site_id}/static-dns")

        if isinstance(response, list):
            entries = response
        elif isinstance(response, dict):
            entries = response.get("data", response.get("entries", []))
        else:
            entries = []

        if limit is not None:
            start = offset or 0
            entries = entries[start : start + limit]

        logger.info(f"Retrieved {len(entries)} static DNS entries for site {site_id}")

        return {"entries": entries, "total": len(entries)}


async def list_static_dns_devices(
    site_id: str,
    settings: Settings,
    limit: int | None = None,
    offset: int | None = None,
) -> dict[str, Any]:
    site_id = validate_site_id(site_id)
    logger = get_logger(__name__, settings.log_level)

    async with UniFiClient(settings) as client:
        await client.authenticate()

        response = await client.get(f"/proxy/network/v2/api/site/{site_id}/static-dns/devices")

        if isinstance(response, list):
            devices = response
        elif isinstance(response, dict):
            devices = response.get("data", response.get("devices", []))
        else:
            devices = []

        if limit is not None:
            start = offset or 0
            devices = devices[start : start + limit]

        logger.info(f"Retrieved {len(devices)} DNS-capable devices for site {site_id}")

        return {"devices": devices, "total": len(devices)}


async def create_static_dns_entry(
    site_id: str,
    settings: Settings,
    hostname: str,
    ip_address: str,
    enabled: bool = True,
    description: str | None = None,
    confirm: bool = False,
    dry_run: bool = False,
) -> dict[str, Any]:
    site_id = validate_site_id(site_id)
    validate_confirmation(confirm, "create_static_dns_entry")
    logger = get_logger(__name__, settings.log_level)

    if not hostname or len(hostname) > 253:
        raise ValidationError("Hostname must be 1-253 characters")

    if not ip_address:
        raise ValidationError("IP address is required")

    parameters = {
        "site_id": site_id,
        "hostname": hostname,
        "ip_address": ip_address,
        "enabled": enabled,
        "description": description,
    }

    if dry_run:
        logger.info(f"DRY RUN: Would create DNS entry '{hostname}' -> {ip_address}")
        log_audit(
            operation="create_static_dns_entry",
            parameters=parameters,
            result="dry_run",
            site_id=site_id,
            dry_run=True,
        )
        return {"dry_run": True, "would_create": parameters}

    async with UniFiClient(settings) as client:
        await client.authenticate()

        payload = {
            "hostname": hostname,
            "ipAddress": ip_address,
            "enabled": enabled,
        }
        if description:
            payload["description"] = description

        response = await client.post(
            f"/proxy/network/v2/api/site/{site_id}/static-dns", json_data=payload
        )

        log_audit(
            operation="create_static_dns_entry",
            parameters=parameters,
            result="success",
            site_id=site_id,
            dry_run=False,
        )

        logger.info(f"Created DNS entry '{hostname}' -> {ip_address}")

        return response if isinstance(response, dict) else {"data": response}


async def delete_static_dns_entry(
    site_id: str,
    settings: Settings,
    entry_id: str,
    confirm: bool = False,
    dry_run: bool = False,
) -> dict[str, Any]:
    site_id = validate_site_id(site_id)
    validate_confirmation(confirm, "delete_static_dns_entry")
    logger = get_logger(__name__, settings.log_level)

    if not entry_id:
        raise ValidationError("Entry ID is required")

    parameters = {"site_id": site_id, "entry_id": entry_id}

    if dry_run:
        logger.info(f"DRY RUN: Would delete DNS entry '{entry_id}'")
        log_audit(
            operation="delete_static_dns_entry",
            parameters=parameters,
            result="dry_run",
            site_id=site_id,
            dry_run=True,
        )
        return {"dry_run": True, "would_delete": entry_id}

    async with UniFiClient(settings) as client:
        await client.authenticate()

        response = await client.delete(
            f"/proxy/network/v2/api/site/{site_id}/static-dns/{entry_id}"
        )

        log_audit(
            operation="delete_static_dns_entry",
            parameters=parameters,
            result="success",
            site_id=site_id,
            dry_run=False,
        )

        logger.info(f"Deleted DNS entry '{entry_id}'")

        return {"status": "deleted", "entry_id": entry_id}
