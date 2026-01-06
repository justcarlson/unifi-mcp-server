"""Port management MCP tools for UniFi switch/device ports."""

from typing import Any

from ..api import UniFiClient
from ..config import Settings
from ..models.port import MACTableEntry, PortAnomaly, PortEntry, PortStatistics
from ..utils import (
    ResourceNotFoundError,
    ValidationError,
    get_logger,
    log_audit,
    validate_confirmation,
    validate_mac_address,
    validate_site_id,
)


async def list_device_ports(
    site_id: str,
    device_id: str,
    settings: Settings,
    media_type: str | None = None,
    up_only: bool = False,
) -> list[dict[str, Any]]:
    """List all ports for a device with optional filtering.

    Args:
        site_id: Site identifier
        device_id: Device identifier
        settings: Application settings
        media_type: Filter by media type (GE, SFP, SFP+, 2.5GE)
        up_only: If True, only return ports with link up

    Returns:
        List of port dictionaries

    Raises:
        ResourceNotFoundError: If device not found
    """
    site_id = validate_site_id(site_id)
    logger = get_logger(__name__, settings.log_level)

    async with UniFiClient(settings) as client:
        await client.authenticate()

        response = await client.get(f"/ea/sites/{site_id}/devices")
        devices_data = response if isinstance(response, list) else response.get("data", [])

        for device in devices_data:
            if device.get("_id") == device_id:
                port_table = device.get("port_table", [])

                ports = []
                for port_data in port_table:
                    if media_type and port_data.get("media", "").upper() != media_type.upper():
                        continue
                    if up_only and not port_data.get("up", False):
                        continue
                    port = PortEntry(**port_data)
                    ports.append(port.model_dump())

                logger.info(f"Listed {len(ports)} ports for device {device_id}")
                return ports

        raise ResourceNotFoundError("device", device_id)


async def get_port_details(
    site_id: str,
    device_id: str,
    port_idx: int,
    settings: Settings,
) -> dict[str, Any]:
    """Get detailed information for a specific port.

    Args:
        site_id: Site identifier
        device_id: Device identifier
        port_idx: Port index (1-based)
        settings: Application settings

    Returns:
        Port details dictionary

    Raises:
        ResourceNotFoundError: If device or port not found
    """
    site_id = validate_site_id(site_id)
    logger = get_logger(__name__, settings.log_level)

    async with UniFiClient(settings) as client:
        await client.authenticate()

        response = await client.get(f"/ea/sites/{site_id}/devices")
        devices_data = response if isinstance(response, list) else response.get("data", [])

        for device in devices_data:
            if device.get("_id") == device_id:
                port_table = device.get("port_table", [])

                for port_data in port_table:
                    if port_data.get("port_idx") == port_idx:
                        port = PortEntry(**port_data)
                        logger.info(f"Retrieved port {port_idx} details for device {device_id}")
                        return port.model_dump()

                raise ResourceNotFoundError("port", str(port_idx))

        raise ResourceNotFoundError("device", device_id)


async def get_port_statistics(
    site_id: str,
    device_id: str,
    port_idx: int,
    settings: Settings,
) -> dict[str, Any]:
    """Get real-time statistics for a specific port.

    Args:
        site_id: Site identifier
        device_id: Device identifier
        port_idx: Port index (1-based)
        settings: Application settings

    Returns:
        Port statistics dictionary with rx/tx bytes, packets, rates, and totals

    Raises:
        ResourceNotFoundError: If device or port not found
    """
    site_id = validate_site_id(site_id)
    logger = get_logger(__name__, settings.log_level)

    async with UniFiClient(settings) as client:
        await client.authenticate()

        response = await client.get(f"/ea/sites/{site_id}/devices")
        devices_data = response if isinstance(response, list) else response.get("data", [])

        for device in devices_data:
            if device.get("_id") == device_id:
                device_mac = device.get("mac", "")
                port_table = device.get("port_table", [])

                for port_data in port_table:
                    if port_data.get("port_idx") == port_idx:
                        stats = PortStatistics(
                            port_idx=port_idx,
                            device_mac=device_mac,
                            rx_bytes=port_data.get("rx_bytes", 0),
                            tx_bytes=port_data.get("tx_bytes", 0),
                            rx_packets=port_data.get("rx_packets", 0),
                            tx_packets=port_data.get("tx_packets", 0),
                            rx_rate=port_data.get("rx_bytes-r", 0),
                            tx_rate=port_data.get("tx_bytes-r", 0),
                            rx_errors=port_data.get("rx_errors", 0),
                            tx_errors=port_data.get("tx_errors", 0),
                            rx_dropped=port_data.get("rx_dropped", 0),
                            tx_dropped=port_data.get("tx_dropped", 0),
                        )
                        logger.info(
                            f"Retrieved statistics for port {port_idx} on device {device_id}"
                        )
                        return stats.model_dump()

                raise ResourceNotFoundError("port", str(port_idx))

        raise ResourceNotFoundError("device", device_id)


async def list_ports_by_media_type(
    site_id: str,
    media_type: str,
    settings: Settings,
) -> list[dict[str, Any]]:
    """List all ports across all devices filtered by media type.

    Args:
        site_id: Site identifier
        media_type: Media type filter (GE, SFP, SFP+, 2.5GE)
        settings: Application settings

    Returns:
        List of port dictionaries with device information
    """
    site_id = validate_site_id(site_id)
    logger = get_logger(__name__, settings.log_level)

    async with UniFiClient(settings) as client:
        await client.authenticate()

        response = await client.get(f"/ea/sites/{site_id}/devices")
        devices_data = response if isinstance(response, list) else response.get("data", [])

        matching_ports = []
        for device in devices_data:
            device_mac = device.get("mac", "")
            device_name = device.get("name", "Unknown")
            port_table = device.get("port_table", [])

            for port_data in port_table:
                if port_data.get("media", "").upper() == media_type.upper():
                    port = PortEntry(**port_data)
                    port_dict = port.model_dump()
                    port_dict["device_mac"] = device_mac
                    port_dict["device_name"] = device_name
                    matching_ports.append(port_dict)

        logger.info(f"Found {len(matching_ports)} {media_type} ports in site {site_id}")
        return matching_ports


async def get_port_mac_table(
    site_id: str,
    device_mac: str,
    port_idx: int,
    settings: Settings,
) -> list[dict[str, Any]]:
    """Get MAC address table for a specific port.

    Extracts MAC table entries from the port_table data in device stats.
    Note: MAC table data is only available when the port has connected devices
    and the switch supports MAC address learning.

    Args:
        site_id: Site identifier
        device_mac: Device MAC address
        port_idx: Port index (1-based)
        settings: Application settings

    Returns:
        List of MAC table entries

    Raises:
        ResourceNotFoundError: If device or port not found
    """
    site_id = validate_site_id(site_id)
    device_mac = validate_mac_address(device_mac)
    logger = get_logger(__name__, settings.log_level)

    async with UniFiClient(settings) as client:
        await client.authenticate()

        # Use the standard devices endpoint which includes port_table with mac_table
        response = await client.get(f"/ea/sites/{site_id}/devices")
        devices_data = response if isinstance(response, list) else response.get("data", [])

        for device in devices_data:
            if device.get("mac", "").lower() == device_mac.lower():
                port_table = device.get("port_table", [])

                for port in port_table:
                    if port.get("port_idx") == port_idx:
                        mac_table = port.get("mac_table", [])
                        entries = [MACTableEntry(**entry).model_dump() for entry in mac_table]
                        logger.info(f"Retrieved {len(entries)} MAC entries for port {port_idx}")
                        return entries

                raise ResourceNotFoundError("port", str(port_idx))

        raise ResourceNotFoundError("device", device_mac)


async def list_port_anomalies(
    site_id: str,
    settings: Settings,
    device_mac: str | None = None,
) -> list[dict[str, Any]]:
    """List AI-detected port anomalies for a site.

    Args:
        site_id: Site identifier
        settings: Application settings
        device_mac: Optional filter by device MAC address

    Returns:
        List of port anomaly dictionaries
    """
    site_id = validate_site_id(site_id)
    logger = get_logger(__name__, settings.log_level)

    async with UniFiClient(settings) as client:
        await client.authenticate()

        response = await client.get(f"/v2/api/site/{site_id}/ports/port-anomalies")
        anomalies_data = response if isinstance(response, list) else response.get("data", [])

        anomalies = []
        for anomaly_data in anomalies_data:
            if device_mac and anomaly_data.get("device_mac", "").lower() != device_mac.lower():
                continue
            anomaly = PortAnomaly(**anomaly_data)
            anomalies.append(anomaly.model_dump())

        logger.info(f"Found {len(anomalies)} port anomalies in site {site_id}")
        return anomalies


VALID_POE_MODES = {"off", "auto", "pasv24"}


async def update_port_config(
    site_id: str,
    device_id: str,
    port_idx: int,
    settings: Settings,
    name: str | None = None,
    poe_mode: str | None = None,
    speed: int | None = None,
    native_vlan_id: str | None = None,
    confirm: bool = False,
    dry_run: bool = False,
) -> dict[str, Any]:
    """Update port configuration settings.

    Args:
        site_id: Site identifier
        device_id: Device identifier
        port_idx: Port index (1-based)
        settings: Application settings
        name: New port display name
        poe_mode: PoE mode (off, auto, pasv24)
        speed: Port speed override in Mbps
        native_vlan_id: Native VLAN network configuration ID
        confirm: Must be True to execute (safety)
        dry_run: Preview changes without applying

    Returns:
        Update result dictionary

    Raises:
        ValidationError: If confirm is False or invalid parameters provided
        ResourceNotFoundError: If device or port not found
    """
    site_id = validate_site_id(site_id)
    validate_confirmation(confirm, "port configuration operation")
    logger = get_logger(__name__, settings.log_level)

    if poe_mode is not None and poe_mode not in VALID_POE_MODES:
        raise ValidationError(
            f"Invalid poe_mode '{poe_mode}'. Must be one of: {sorted(VALID_POE_MODES)}"
        )

    parameters = {
        "site_id": site_id,
        "device_id": device_id,
        "port_idx": port_idx,
        "name": name,
        "poe_mode": poe_mode,
        "speed": speed,
        "native_vlan_id": native_vlan_id,
    }

    if dry_run:
        logger.info(f"DRY RUN: Would update port {port_idx} on device {device_id}")
        log_audit(
            operation="update_port_config",
            parameters=parameters,
            result="dry_run",
            site_id=site_id,
            dry_run=True,
        )
        return {"dry_run": True, "would_update": parameters}

    async with UniFiClient(settings) as client:
        await client.authenticate()

        response = await client.get(f"/ea/sites/{site_id}/devices")
        devices_data = response if isinstance(response, list) else response.get("data", [])

        device = None
        for d in devices_data:
            if d.get("_id") == device_id:
                device = d
                break

        if not device:
            raise ResourceNotFoundError("device", device_id)

        port_table = device.get("port_table", [])
        port_exists = any(p.get("port_idx") == port_idx for p in port_table)
        if not port_exists:
            raise ResourceNotFoundError("port", str(port_idx))

        port_overrides = device.get("port_overrides", [])
        existing_override = None
        for override in port_overrides:
            if override.get("port_idx") == port_idx:
                existing_override = override
                break

        if existing_override:
            new_override = existing_override.copy()
        else:
            new_override = {"port_idx": port_idx}

        if name is not None:
            new_override["name"] = name
        if poe_mode is not None:
            new_override["poe_mode"] = poe_mode
        if speed is not None:
            new_override["speed"] = speed
        if native_vlan_id is not None:
            new_override["native_networkconf_id"] = native_vlan_id

        updated_overrides = [o for o in port_overrides if o.get("port_idx") != port_idx]
        updated_overrides.append(new_override)

        update_data = {"port_overrides": updated_overrides}
        await client.put(f"/ea/sites/{site_id}/devices/{device_id}", json_data=update_data)

        logger.info(f"Updated port {port_idx} on device {device_id}")
        log_audit(
            operation="update_port_config",
            parameters=parameters,
            result="success",
            site_id=site_id,
        )

        return {
            "success": True,
            "port_idx": port_idx,
            "device_id": device_id,
            "changes": new_override,
        }


async def set_port_poe_mode(
    site_id: str,
    device_id: str,
    port_idx: int,
    poe_mode: str,
    settings: Settings,
    confirm: bool = False,
    dry_run: bool = False,
) -> dict[str, Any]:
    """Set PoE mode for a specific port.

    Args:
        site_id: Site identifier
        device_id: Device identifier
        port_idx: Port index (1-based)
        poe_mode: PoE mode (off, auto, pasv24)
        settings: Application settings
        confirm: Must be True to execute (safety)
        dry_run: Preview changes without applying

    Returns:
        Update result dictionary

    Raises:
        ValidationError: If confirm is False or invalid poe_mode provided
        ResourceNotFoundError: If device or port not found
    """
    site_id = validate_site_id(site_id)
    validate_confirmation(confirm, "port PoE configuration operation")
    logger = get_logger(__name__, settings.log_level)

    if poe_mode not in VALID_POE_MODES:
        raise ValidationError(
            f"Invalid poe_mode '{poe_mode}'. Must be one of: {sorted(VALID_POE_MODES)}"
        )

    parameters = {
        "site_id": site_id,
        "device_id": device_id,
        "port_idx": port_idx,
        "poe_mode": poe_mode,
    }

    if dry_run:
        logger.info(f"DRY RUN: Would set PoE mode '{poe_mode}' on port {port_idx}")
        log_audit(
            operation="set_port_poe_mode",
            parameters=parameters,
            result="dry_run",
            site_id=site_id,
            dry_run=True,
        )
        return {"dry_run": True, "would_set_poe_mode": poe_mode, "port_idx": port_idx}

    async with UniFiClient(settings) as client:
        await client.authenticate()

        response = await client.get(f"/ea/sites/{site_id}/devices")
        devices_data = response if isinstance(response, list) else response.get("data", [])

        device = None
        for d in devices_data:
            if d.get("_id") == device_id:
                device = d
                break

        if not device:
            raise ResourceNotFoundError("device", device_id)

        port_table = device.get("port_table", [])
        port_exists = any(p.get("port_idx") == port_idx for p in port_table)
        if not port_exists:
            raise ResourceNotFoundError("port", str(port_idx))

        port_overrides = device.get("port_overrides", [])
        existing_override = None
        for override in port_overrides:
            if override.get("port_idx") == port_idx:
                existing_override = override
                break

        if existing_override:
            new_override = existing_override.copy()
        else:
            new_override = {"port_idx": port_idx}

        new_override["poe_mode"] = poe_mode

        updated_overrides = [o for o in port_overrides if o.get("port_idx") != port_idx]
        updated_overrides.append(new_override)

        update_data = {"port_overrides": updated_overrides}
        await client.put(f"/ea/sites/{site_id}/devices/{device_id}", json_data=update_data)

        logger.info(f"Set PoE mode '{poe_mode}' on port {port_idx} of device {device_id}")
        log_audit(
            operation="set_port_poe_mode",
            parameters=parameters,
            result="success",
            site_id=site_id,
        )

        return {
            "success": True,
            "port_idx": port_idx,
            "device_id": device_id,
            "poe_mode": poe_mode,
        }


async def set_port_vlan(
    site_id: str,
    device_id: str,
    port_idx: int,
    native_vlan_id: str,
    settings: Settings,
    tagged_vlan_ids: list[str] | None = None,
    confirm: bool = False,
    dry_run: bool = False,
) -> dict[str, Any]:
    """Set VLAN configuration for a specific port.

    Args:
        site_id: Site identifier
        device_id: Device identifier
        port_idx: Port index (1-based)
        native_vlan_id: Native VLAN network configuration ID
        settings: Application settings
        tagged_vlan_ids: List of tagged VLAN network configuration IDs
        confirm: Must be True to execute (safety)
        dry_run: Preview changes without applying

    Returns:
        Update result dictionary

    Raises:
        ValidationError: If confirm is False
        ResourceNotFoundError: If device or port not found
    """
    site_id = validate_site_id(site_id)
    validate_confirmation(confirm, "port VLAN configuration operation")
    logger = get_logger(__name__, settings.log_level)

    parameters = {
        "site_id": site_id,
        "device_id": device_id,
        "port_idx": port_idx,
        "native_vlan_id": native_vlan_id,
        "tagged_vlan_ids": tagged_vlan_ids,
    }

    if dry_run:
        logger.info(f"DRY RUN: Would set VLAN on port {port_idx}")
        log_audit(
            operation="set_port_vlan",
            parameters=parameters,
            result="dry_run",
            site_id=site_id,
            dry_run=True,
        )
        return {"dry_run": True, "would_set_vlan": native_vlan_id, "port_idx": port_idx}

    async with UniFiClient(settings) as client:
        await client.authenticate()

        response = await client.get(f"/ea/sites/{site_id}/devices")
        devices_data = response if isinstance(response, list) else response.get("data", [])

        device = None
        for d in devices_data:
            if d.get("_id") == device_id:
                device = d
                break

        if not device:
            raise ResourceNotFoundError("device", device_id)

        port_table = device.get("port_table", [])
        port_exists = any(p.get("port_idx") == port_idx for p in port_table)
        if not port_exists:
            raise ResourceNotFoundError("port", str(port_idx))

        port_overrides = device.get("port_overrides", [])
        existing_override = None
        for override in port_overrides:
            if override.get("port_idx") == port_idx:
                existing_override = override
                break

        if existing_override:
            new_override = existing_override.copy()
        else:
            new_override = {"port_idx": port_idx}

        new_override["native_networkconf_id"] = native_vlan_id

        if tagged_vlan_ids is not None:
            new_override["tagged_vlan_mgmt"] = "custom"
            new_override["voice_networkconf_id"] = ""
            new_override["excluded_networkconf_ids"] = []

        updated_overrides = [o for o in port_overrides if o.get("port_idx") != port_idx]
        updated_overrides.append(new_override)

        update_data = {"port_overrides": updated_overrides}
        await client.put(f"/ea/sites/{site_id}/devices/{device_id}", json_data=update_data)

        logger.info(f"Set VLAN '{native_vlan_id}' on port {port_idx} of device {device_id}")
        log_audit(
            operation="set_port_vlan",
            parameters=parameters,
            result="success",
            site_id=site_id,
        )

        return {
            "success": True,
            "port_idx": port_idx,
            "device_id": device_id,
            "native_vlan_id": native_vlan_id,
            "tagged_vlan_ids": tagged_vlan_ids,
        }
