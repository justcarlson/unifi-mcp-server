"""Port management MCP tools for UniFi switch/device ports."""

from typing import Any

from ..api import UniFiClient
from ..config import Settings
from ..models.port import MACTableEntry, PortAnomaly, PortEntry, PortStatistics
from ..utils import (
    ResourceNotFoundError,
    get_logger,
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

        response = await client.get(f"/api/s/{site_id}/stat/device")
        devices_data = response.get("data", []) if isinstance(response, dict) else response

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

        response = await client.get(f"/api/s/{site_id}/stat/device")
        devices_data = response.get("data", []) if isinstance(response, dict) else response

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

        response = await client.get(f"/api/s/{site_id}/stat/device")
        devices_data = response.get("data", []) if isinstance(response, dict) else response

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

        response = await client.get(f"/api/s/{site_id}/stat/device")
        devices_data = response.get("data", []) if isinstance(response, dict) else response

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

        response = await client.get(f"/v2/api/site/{site_id}/ports/mac-tables")
        devices_data = response if isinstance(response, list) else response.get("data", [])

        for device in devices_data:
            if device.get("mac", "").lower() == device_mac.lower():
                ports = device.get("ports", [])

                for port in ports:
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
