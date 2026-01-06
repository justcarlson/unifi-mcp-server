"""Unit tests for src/tools/ports.py."""

from unittest.mock import AsyncMock, MagicMock, call, patch

import pytest

from src.utils.exceptions import ResourceNotFoundError, ValidationError


@pytest.fixture
def mock_settings():
    settings = MagicMock()
    settings.log_level = "INFO"
    settings.api_type = MagicMock()
    settings.api_type.value = "local"
    settings.base_url = "https://192.168.1.1"
    settings.api_key = "test-key"
    return settings


def create_mock_client(mock_response):
    mock_client = AsyncMock()
    mock_client.get = AsyncMock(return_value=mock_response)
    mock_client.post = AsyncMock(return_value=mock_response)
    mock_client.authenticate = AsyncMock()
    mock_client.__aenter__ = AsyncMock(return_value=mock_client)
    mock_client.__aexit__ = AsyncMock(return_value=False)
    return mock_client


class TestPortToolsEndpointUsage:
    """Verify port tools use /ea/sites/ endpoints for proper API translation.

    Bug: Hardcoded /api/s/ endpoints bypassed client translation, causing 404s.
    Fix: Use /ea/sites/{site_id}/devices which translates for all API types.
    """

    @pytest.mark.asyncio
    async def test_list_device_ports_uses_ea_sites_endpoint(self, mock_settings):
        """list_device_ports must call /ea/sites/default/devices endpoint."""
        from src.tools.ports import list_device_ports

        device = {
            "_id": "507f1f77bcf86cd799439011",
            "mac": "e4:38:83:91:6d:2d",
            "port_table": [{"port_idx": 1, "media": "GE", "up": True}],
        }
        mock_response = [device]

        with patch("src.tools.ports.UniFiClient") as mock_client_class:
            mock_client = create_mock_client(mock_response)
            mock_client_class.return_value = mock_client

            await list_device_ports("default", "507f1f77bcf86cd799439011", mock_settings)

            mock_client.get.assert_called_once()
            endpoint = mock_client.get.call_args[0][0]

            assert endpoint.startswith("/ea/sites/"), (
                f"Expected /ea/sites/ prefix, got: {endpoint}. "
                "Port tools must use translatable endpoint format."
            )
            assert endpoint == "/ea/sites/default/devices"

    @pytest.mark.asyncio
    async def test_get_port_details_uses_ea_sites_endpoint(self, mock_settings):
        """get_port_details must call /ea/sites/default/devices endpoint."""
        from src.tools.ports import get_port_details

        device = {
            "_id": "507f1f77bcf86cd799439011",
            "mac": "e4:38:83:91:6d:2d",
            "port_table": [{"port_idx": 1, "media": "GE", "up": True}],
        }
        mock_response = [device]

        with patch("src.tools.ports.UniFiClient") as mock_client_class:
            mock_client = create_mock_client(mock_response)
            mock_client_class.return_value = mock_client

            await get_port_details("default", "507f1f77bcf86cd799439011", 1, mock_settings)

            mock_client.get.assert_called_once()
            endpoint = mock_client.get.call_args[0][0]
            assert endpoint == "/ea/sites/default/devices"

    @pytest.mark.asyncio
    async def test_get_port_statistics_uses_ea_sites_endpoint(self, mock_settings):
        """get_port_statistics must call /ea/sites/default/devices endpoint."""
        from src.tools.ports import get_port_statistics

        device = {
            "_id": "507f1f77bcf86cd799439011",
            "mac": "e4:38:83:91:6d:2d",
            "port_table": [{"port_idx": 1, "media": "GE", "up": True}],
        }
        mock_response = [device]

        with patch("src.tools.ports.UniFiClient") as mock_client_class:
            mock_client = create_mock_client(mock_response)
            mock_client_class.return_value = mock_client

            await get_port_statistics("default", "507f1f77bcf86cd799439011", 1, mock_settings)

            mock_client.get.assert_called_once()
            endpoint = mock_client.get.call_args[0][0]
            assert endpoint == "/ea/sites/default/devices"

    @pytest.mark.asyncio
    async def test_list_ports_by_media_type_uses_ea_sites_endpoint(self, mock_settings):
        """list_ports_by_media_type must call /ea/sites/default/devices endpoint."""
        from src.tools.ports import list_ports_by_media_type

        device = {
            "_id": "507f1f77bcf86cd799439011",
            "mac": "e4:38:83:91:6d:2d",
            "port_table": [{"port_idx": 1, "media": "GE", "up": True}],
        }
        mock_response = [device]

        with patch("src.tools.ports.UniFiClient") as mock_client_class:
            mock_client = create_mock_client(mock_response)
            mock_client_class.return_value = mock_client

            await list_ports_by_media_type("default", "GE", mock_settings)

            mock_client.get.assert_called_once()
            endpoint = mock_client.get.call_args[0][0]
            assert endpoint == "/ea/sites/default/devices"

    @pytest.mark.asyncio
    async def test_update_port_config_uses_ea_sites_endpoints(self, mock_settings):
        """update_port_config must use /ea/sites/ endpoints for GET and PUT."""
        from src.tools.ports import update_port_config

        device = {
            "_id": "507f1f77bcf86cd799439011",
            "mac": "e4:38:83:91:6d:2d",
            "port_table": [{"port_idx": 1, "media": "GE", "up": True}],
            "port_overrides": [],
        }

        mock_client = AsyncMock()
        mock_client.get = AsyncMock(return_value=[device])
        mock_client.put = AsyncMock(return_value={"data": [device]})
        mock_client.authenticate = AsyncMock()
        mock_client.__aenter__ = AsyncMock(return_value=mock_client)
        mock_client.__aexit__ = AsyncMock(return_value=False)

        with patch("src.tools.ports.UniFiClient") as mock_client_class:
            mock_client_class.return_value = mock_client

            await update_port_config(
                "default",
                "507f1f77bcf86cd799439011",
                1,
                mock_settings,
                name="Test Port",
                confirm=True,
            )

            get_endpoint = mock_client.get.call_args[0][0]
            assert get_endpoint == "/ea/sites/default/devices"

            mock_client.put.assert_called_once()
            put_endpoint = mock_client.put.call_args[0][0]
            assert put_endpoint.startswith("/ea/sites/")


DEVICE_ID_1 = "507f1f77bcf86cd799439011"
DEVICE_MAC_1 = "e4:38:83:91:6d:2d"
DEVICE_MAC_2 = "d8:b3:70:25:ef:27"


def make_port(port_idx=1, media="GE", up=True, speed=1000, poe_enable=False, sfp_found=False):
    return {
        "port_idx": port_idx,
        "ifname": f"eth{port_idx - 1}",
        "media": media,
        "port_poe": media == "GE",
        "poe_caps": 3 if media == "GE" else 0,
        "speed_caps": 1048623,
        "op_mode": "switch",
        "forward": "all",
        "poe_mode": "auto" if poe_enable else "off",
        "poe_enable": poe_enable,
        "autoneg": True,
        "enable": True,
        "full_duplex": True,
        "is_uplink": False,
        "mac": f"e4:38:83:91:6d:{port_idx:02x}",
        "name": f"Port {port_idx}",
        "speed": speed,
        "up": up,
        "rx_bytes": 19550144643807,
        "tx_bytes": 17022665551152,
        "rx_packets": 12345678,
        "tx_packets": 9876543,
        "rx_errors": 0,
        "tx_errors": 0,
        "rx_dropped": 10,
        "tx_dropped": 5,
        "native_networkconf_id": "6507f744e35fa70a9663d80e",
        "sfp_found": sfp_found,
        "satisfaction": 100,
    }


def make_device_with_ports(device_id=DEVICE_ID_1, mac=DEVICE_MAC_1, port_count=8):
    ports = [make_port(i + 1) for i in range(port_count)]
    if port_count > 8:
        ports.append(make_port(port_count + 1, media="SFP+", up=False, speed=0, sfp_found=False))
    return {
        "_id": device_id,
        "mac": mac,
        "name": "Test Switch",
        "model": "USW-Pro-24",
        "type": "usw",
        "state": 1,
        "port_table": ports,
    }


class TestListDevicePorts:
    @pytest.mark.asyncio
    async def test_list_device_ports_success(self, mock_settings):
        from src.tools.ports import list_device_ports

        device = make_device_with_ports(port_count=8)
        mock_response = {"data": [device]}

        with patch("src.tools.ports.UniFiClient") as mock_client_class:
            mock_client_class.return_value = create_mock_client(mock_response)

            result = await list_device_ports("default", DEVICE_ID_1, mock_settings)

            assert len(result) == 8
            assert all(port["media"] == "GE" for port in result)

    @pytest.mark.asyncio
    async def test_list_device_ports_filter_by_media_type(self, mock_settings):
        from src.tools.ports import list_device_ports

        device = make_device_with_ports(port_count=8)
        device["port_table"].append(make_port(9, media="SFP+", up=False))
        device["port_table"].append(make_port(10, media="SFP+", up=True, speed=10000))
        mock_response = {"data": [device]}

        with patch("src.tools.ports.UniFiClient") as mock_client_class:
            mock_client_class.return_value = create_mock_client(mock_response)

            result = await list_device_ports(
                "default", DEVICE_ID_1, mock_settings, media_type="SFP+"
            )

            assert len(result) == 2
            assert all(port["media"] == "SFP+" for port in result)

    @pytest.mark.asyncio
    async def test_list_device_ports_filter_up_only(self, mock_settings):
        from src.tools.ports import list_device_ports

        device = make_device_with_ports(port_count=4)
        device["port_table"][1]["up"] = False
        device["port_table"][3]["up"] = False
        mock_response = {"data": [device]}

        with patch("src.tools.ports.UniFiClient") as mock_client_class:
            mock_client_class.return_value = create_mock_client(mock_response)

            result = await list_device_ports("default", DEVICE_ID_1, mock_settings, up_only=True)

            assert len(result) == 2
            assert all(port["up"] is True for port in result)

    @pytest.mark.asyncio
    async def test_list_device_ports_device_not_found(self, mock_settings):
        from src.tools.ports import list_device_ports

        mock_response = {"data": [make_device_with_ports(device_id="other-device")]}

        with patch("src.tools.ports.UniFiClient") as mock_client_class:
            mock_client_class.return_value = create_mock_client(mock_response)

            with pytest.raises(ResourceNotFoundError):
                await list_device_ports("default", DEVICE_ID_1, mock_settings)

    @pytest.mark.asyncio
    async def test_list_device_ports_empty_port_table(self, mock_settings):
        from src.tools.ports import list_device_ports

        device = {"_id": DEVICE_ID_1, "mac": DEVICE_MAC_1, "port_table": []}
        mock_response = {"data": [device]}

        with patch("src.tools.ports.UniFiClient") as mock_client_class:
            mock_client_class.return_value = create_mock_client(mock_response)

            result = await list_device_ports("default", DEVICE_ID_1, mock_settings)

            assert result == []

    @pytest.mark.asyncio
    async def test_list_device_ports_invalid_site_id(self, mock_settings):
        from src.tools.ports import list_device_ports

        with pytest.raises(ValidationError):
            await list_device_ports("", DEVICE_ID_1, mock_settings)


class TestGetPortDetails:
    @pytest.mark.asyncio
    async def test_get_port_details_success(self, mock_settings):
        from src.tools.ports import get_port_details

        device = make_device_with_ports(port_count=8)
        mock_response = {"data": [device]}

        with patch("src.tools.ports.UniFiClient") as mock_client_class:
            mock_client_class.return_value = create_mock_client(mock_response)

            result = await get_port_details("default", DEVICE_ID_1, 1, mock_settings)

            assert result["port_idx"] == 1
            assert result["media"] == "GE"
            assert result["up"] is True

    @pytest.mark.asyncio
    async def test_get_port_details_sfp_port(self, mock_settings):
        from src.tools.ports import get_port_details

        device = make_device_with_ports(port_count=8)
        device["port_table"].append(
            make_port(9, media="SFP+", up=True, speed=10000, sfp_found=True)
        )
        mock_response = {"data": [device]}

        with patch("src.tools.ports.UniFiClient") as mock_client_class:
            mock_client_class.return_value = create_mock_client(mock_response)

            result = await get_port_details("default", DEVICE_ID_1, 9, mock_settings)

            assert result["port_idx"] == 9
            assert result["media"] == "SFP+"
            assert result["sfp_found"] is True

    @pytest.mark.asyncio
    async def test_get_port_details_port_not_found(self, mock_settings):
        from src.tools.ports import get_port_details

        device = make_device_with_ports(port_count=4)
        mock_response = {"data": [device]}

        with patch("src.tools.ports.UniFiClient") as mock_client_class:
            mock_client_class.return_value = create_mock_client(mock_response)

            with pytest.raises(ResourceNotFoundError, match="port"):
                await get_port_details("default", DEVICE_ID_1, 99, mock_settings)

    @pytest.mark.asyncio
    async def test_get_port_details_device_not_found(self, mock_settings):
        from src.tools.ports import get_port_details

        mock_response = {"data": []}

        with patch("src.tools.ports.UniFiClient") as mock_client_class:
            mock_client_class.return_value = create_mock_client(mock_response)

            with pytest.raises(ResourceNotFoundError, match="device"):
                await get_port_details("default", DEVICE_ID_1, 1, mock_settings)


class TestGetPortStatistics:
    @pytest.mark.asyncio
    async def test_get_port_statistics_success(self, mock_settings):
        from src.tools.ports import get_port_statistics

        device = make_device_with_ports(port_count=8)
        mock_response = {"data": [device]}

        with patch("src.tools.ports.UniFiClient") as mock_client_class:
            mock_client_class.return_value = create_mock_client(mock_response)

            result = await get_port_statistics("default", DEVICE_ID_1, 1, mock_settings)

            assert result["port_idx"] == 1
            assert result["device_mac"] == DEVICE_MAC_1
            assert result["rx_bytes"] == 19550144643807
            assert result["tx_bytes"] == 17022665551152
            assert "total_bytes" in result
            assert result["total_bytes"] == result["rx_bytes"] + result["tx_bytes"]

    @pytest.mark.asyncio
    async def test_get_port_statistics_with_rate(self, mock_settings):
        from src.tools.ports import get_port_statistics

        device = make_device_with_ports(port_count=2)
        device["port_table"][0]["rx_bytes-r"] = 1000000
        device["port_table"][0]["tx_bytes-r"] = 500000
        mock_response = {"data": [device]}

        with patch("src.tools.ports.UniFiClient") as mock_client_class:
            mock_client_class.return_value = create_mock_client(mock_response)

            result = await get_port_statistics("default", DEVICE_ID_1, 1, mock_settings)

            assert result["rx_rate"] == 1000000
            assert result["tx_rate"] == 500000

    @pytest.mark.asyncio
    async def test_get_port_statistics_port_not_found(self, mock_settings):
        from src.tools.ports import get_port_statistics

        device = make_device_with_ports(port_count=4)
        mock_response = {"data": [device]}

        with patch("src.tools.ports.UniFiClient") as mock_client_class:
            mock_client_class.return_value = create_mock_client(mock_response)

            with pytest.raises(ResourceNotFoundError, match="port"):
                await get_port_statistics("default", DEVICE_ID_1, 99, mock_settings)


class TestListPortsByMediaType:
    @pytest.mark.asyncio
    async def test_list_ports_by_media_type_success(self, mock_settings):
        from src.tools.ports import list_ports_by_media_type

        device1 = make_device_with_ports(device_id="dev1", mac="aa:bb:cc:dd:ee:01", port_count=8)
        device2 = make_device_with_ports(device_id="dev2", mac="aa:bb:cc:dd:ee:02", port_count=4)
        device2["port_table"].append(make_port(5, media="SFP+"))
        device2["port_table"].append(make_port(6, media="SFP+"))
        mock_response = {"data": [device1, device2]}

        with patch("src.tools.ports.UniFiClient") as mock_client_class:
            mock_client_class.return_value = create_mock_client(mock_response)

            result = await list_ports_by_media_type("default", "SFP+", mock_settings)

            assert len(result) == 2
            assert all(port["media"] == "SFP+" for port in result)

    @pytest.mark.asyncio
    async def test_list_ports_by_media_type_ge(self, mock_settings):
        from src.tools.ports import list_ports_by_media_type

        device = make_device_with_ports(port_count=8)
        device["port_table"].append(make_port(9, media="SFP+"))
        mock_response = {"data": [device]}

        with patch("src.tools.ports.UniFiClient") as mock_client_class:
            mock_client_class.return_value = create_mock_client(mock_response)

            result = await list_ports_by_media_type("default", "GE", mock_settings)

            assert len(result) == 8
            assert all(port["media"] == "GE" for port in result)

    @pytest.mark.asyncio
    async def test_list_ports_by_media_type_empty(self, mock_settings):
        from src.tools.ports import list_ports_by_media_type

        device = make_device_with_ports(port_count=8)
        mock_response = {"data": [device]}

        with patch("src.tools.ports.UniFiClient") as mock_client_class:
            mock_client_class.return_value = create_mock_client(mock_response)

            result = await list_ports_by_media_type("default", "SFP+", mock_settings)

            assert result == []

    @pytest.mark.asyncio
    async def test_list_ports_by_media_type_case_insensitive(self, mock_settings):
        from src.tools.ports import list_ports_by_media_type

        device = make_device_with_ports(port_count=4)
        device["port_table"].append(make_port(5, media="SFP+"))
        mock_response = {"data": [device]}

        with patch("src.tools.ports.UniFiClient") as mock_client_class:
            mock_client_class.return_value = create_mock_client(mock_response)

            result = await list_ports_by_media_type("default", "sfp+", mock_settings)

            assert len(result) == 1


class TestGetPortMacTable:
    @pytest.mark.asyncio
    async def test_get_port_mac_table_success(self, mock_settings):
        from src.tools.ports import get_port_mac_table

        mock_response = [
            {
                "mac": DEVICE_MAC_2,
                "port_table": [
                    {
                        "port_idx": 3,
                        "mac_table": [
                            {"age": 514, "mac": "90:48:6c:f5:bd:e2", "vlan": 1},
                            {"age": 649, "mac": "d8:e3:5e:c5:9e:c0", "vlan": 1},
                        ],
                    }
                ],
            }
        ]

        with patch("src.tools.ports.UniFiClient") as mock_client_class:
            mock_client_class.return_value = create_mock_client(mock_response)

            result = await get_port_mac_table("default", DEVICE_MAC_2, 3, mock_settings)

            assert len(result) == 2
            assert result[0]["mac"] == "90:48:6c:f5:bd:e2"
            assert result[0]["vlan"] == 1

    @pytest.mark.asyncio
    async def test_get_port_mac_table_empty(self, mock_settings):
        from src.tools.ports import get_port_mac_table

        mock_response = [
            {
                "mac": DEVICE_MAC_2,
                "port_table": [
                    {
                        "port_idx": 3,
                        "mac_table": [],
                    }
                ],
            }
        ]

        with patch("src.tools.ports.UniFiClient") as mock_client_class:
            mock_client_class.return_value = create_mock_client(mock_response)

            result = await get_port_mac_table("default", DEVICE_MAC_2, 3, mock_settings)

            assert result == []

    @pytest.mark.asyncio
    async def test_get_port_mac_table_device_not_found(self, mock_settings):
        from src.tools.ports import get_port_mac_table

        mock_response = []

        with patch("src.tools.ports.UniFiClient") as mock_client_class:
            mock_client_class.return_value = create_mock_client(mock_response)

            with pytest.raises(ResourceNotFoundError, match="device"):
                await get_port_mac_table("default", DEVICE_MAC_2, 3, mock_settings)

    @pytest.mark.asyncio
    async def test_get_port_mac_table_port_not_found(self, mock_settings):
        from src.tools.ports import get_port_mac_table

        mock_response = [
            {
                "mac": DEVICE_MAC_2,
                "port_table": [
                    {"port_idx": 1, "mac_table": []},
                    {"port_idx": 2, "mac_table": []},
                ],
            }
        ]

        with patch("src.tools.ports.UniFiClient") as mock_client_class:
            mock_client_class.return_value = create_mock_client(mock_response)

            with pytest.raises(ResourceNotFoundError, match="port"):
                await get_port_mac_table("default", DEVICE_MAC_2, 99, mock_settings)


class TestListPortAnomalies:
    @pytest.mark.asyncio
    async def test_list_port_anomalies_success(self, mock_settings):
        from src.tools.ports import list_port_anomalies

        mock_response = {
            "data": [
                {
                    "device_mac": DEVICE_MAC_1,
                    "port_idx": 3,
                    "anomaly_type": "high_error_rate",
                    "score": 85,
                    "timestamp": 1704067200,
                },
                {
                    "device_mac": DEVICE_MAC_2,
                    "port_idx": 1,
                    "anomaly_type": "link_flapping",
                    "score": 70,
                    "timestamp": 1704067300,
                },
            ]
        }

        with patch("src.tools.ports.UniFiClient") as mock_client_class:
            mock_client_class.return_value = create_mock_client(mock_response)

            result = await list_port_anomalies("default", mock_settings)

            assert len(result) == 2
            assert result[0]["anomaly_type"] == "high_error_rate"

    @pytest.mark.asyncio
    async def test_list_port_anomalies_filter_by_device(self, mock_settings):
        from src.tools.ports import list_port_anomalies

        mock_response = {
            "data": [
                {
                    "device_mac": DEVICE_MAC_1,
                    "port_idx": 3,
                    "anomaly_type": "error",
                    "score": 85,
                    "timestamp": 1704067200,
                },
                {
                    "device_mac": DEVICE_MAC_2,
                    "port_idx": 1,
                    "anomaly_type": "flap",
                    "score": 70,
                    "timestamp": 1704067300,
                },
            ]
        }

        with patch("src.tools.ports.UniFiClient") as mock_client_class:
            mock_client_class.return_value = create_mock_client(mock_response)

            result = await list_port_anomalies("default", mock_settings, device_mac=DEVICE_MAC_1)

            assert len(result) == 1
            assert result[0]["device_mac"] == DEVICE_MAC_1

    @pytest.mark.asyncio
    async def test_list_port_anomalies_empty(self, mock_settings):
        from src.tools.ports import list_port_anomalies

        mock_response = {"data": []}

        with patch("src.tools.ports.UniFiClient") as mock_client_class:
            mock_client_class.return_value = create_mock_client(mock_response)

            result = await list_port_anomalies("default", mock_settings)

            assert result == []

    @pytest.mark.asyncio
    async def test_list_port_anomalies_list_response(self, mock_settings):
        from src.tools.ports import list_port_anomalies

        mock_response = [
            {
                "device_mac": DEVICE_MAC_1,
                "port_idx": 3,
                "anomaly_type": "error",
                "score": 85,
                "timestamp": 1704067200,
            },
        ]

        with patch("src.tools.ports.UniFiClient") as mock_client_class:
            mock_client_class.return_value = create_mock_client(mock_response)

            result = await list_port_anomalies("default", mock_settings)

            assert len(result) == 1


class TestUpdatePortConfig:
    @pytest.mark.asyncio
    async def test_update_port_config_requires_confirm(self, mock_settings):
        from src.tools.ports import update_port_config

        with pytest.raises(ValidationError):
            await update_port_config("default", DEVICE_ID_1, 1, mock_settings, name="New Name")

    @pytest.mark.asyncio
    async def test_update_port_config_dry_run(self, mock_settings):
        from src.tools.ports import update_port_config

        device = make_device_with_ports(port_count=8)
        mock_response = {"data": [device]}

        with patch("src.tools.ports.UniFiClient") as mock_client_class:
            mock_client_class.return_value = create_mock_client(mock_response)

            result = await update_port_config(
                "default",
                DEVICE_ID_1,
                1,
                mock_settings,
                name="New Name",
                confirm=True,
                dry_run=True,
            )

            assert result["dry_run"] is True
            assert "would_update" in result

    @pytest.mark.asyncio
    async def test_update_port_config_success(self, mock_settings):
        from src.tools.ports import update_port_config

        device = make_device_with_ports(port_count=8)
        mock_response = {"data": [device]}

        mock_client = AsyncMock()
        mock_client.get = AsyncMock(return_value=mock_response)
        mock_client.put = AsyncMock(return_value={"data": [device]})
        mock_client.authenticate = AsyncMock()
        mock_client.__aenter__ = AsyncMock(return_value=mock_client)
        mock_client.__aexit__ = AsyncMock(return_value=False)

        with patch("src.tools.ports.UniFiClient") as mock_client_class:
            mock_client_class.return_value = mock_client

            result = await update_port_config(
                "default",
                DEVICE_ID_1,
                1,
                mock_settings,
                name="New Port Name",
                confirm=True,
            )

            assert result["success"] is True
            assert result["port_idx"] == 1
            mock_client.put.assert_called_once()

    @pytest.mark.asyncio
    async def test_update_port_config_device_not_found(self, mock_settings):
        from src.tools.ports import update_port_config

        mock_response = {"data": []}

        with patch("src.tools.ports.UniFiClient") as mock_client_class:
            mock_client_class.return_value = create_mock_client(mock_response)

            with pytest.raises(ResourceNotFoundError, match="device"):
                await update_port_config(
                    "default",
                    DEVICE_ID_1,
                    1,
                    mock_settings,
                    name="Test",
                    confirm=True,
                )

    @pytest.mark.asyncio
    async def test_update_port_config_port_not_found(self, mock_settings):
        from src.tools.ports import update_port_config

        device = make_device_with_ports(port_count=4)
        mock_response = {"data": [device]}

        with patch("src.tools.ports.UniFiClient") as mock_client_class:
            mock_client_class.return_value = create_mock_client(mock_response)

            with pytest.raises(ResourceNotFoundError, match="port"):
                await update_port_config(
                    "default",
                    DEVICE_ID_1,
                    99,
                    mock_settings,
                    name="Test",
                    confirm=True,
                )

    @pytest.mark.asyncio
    async def test_update_port_config_multiple_fields(self, mock_settings):
        from src.tools.ports import update_port_config

        device = make_device_with_ports(port_count=8)
        mock_response = {"data": [device]}

        mock_client = AsyncMock()
        mock_client.get = AsyncMock(return_value=mock_response)
        mock_client.put = AsyncMock(return_value={"data": [device]})
        mock_client.authenticate = AsyncMock()
        mock_client.__aenter__ = AsyncMock(return_value=mock_client)
        mock_client.__aexit__ = AsyncMock(return_value=False)

        with patch("src.tools.ports.UniFiClient") as mock_client_class:
            mock_client_class.return_value = mock_client

            result = await update_port_config(
                "default",
                DEVICE_ID_1,
                1,
                mock_settings,
                name="New Name",
                poe_mode="auto",
                speed=100,
                confirm=True,
            )

            assert result["success"] is True


class TestSetPortPoeMode:
    @pytest.mark.asyncio
    async def test_set_port_poe_mode_requires_confirm(self, mock_settings):
        from src.tools.ports import set_port_poe_mode

        with pytest.raises(ValidationError):
            await set_port_poe_mode("default", DEVICE_ID_1, 1, "auto", mock_settings)

    @pytest.mark.asyncio
    async def test_set_port_poe_mode_dry_run(self, mock_settings):
        from src.tools.ports import set_port_poe_mode

        device = make_device_with_ports(port_count=8)
        mock_response = {"data": [device]}

        with patch("src.tools.ports.UniFiClient") as mock_client_class:
            mock_client_class.return_value = create_mock_client(mock_response)

            result = await set_port_poe_mode(
                "default",
                DEVICE_ID_1,
                1,
                "auto",
                mock_settings,
                confirm=True,
                dry_run=True,
            )

            assert result["dry_run"] is True
            assert "would_set_poe_mode" in result

    @pytest.mark.asyncio
    async def test_set_port_poe_mode_success(self, mock_settings):
        from src.tools.ports import set_port_poe_mode

        device = make_device_with_ports(port_count=8)
        mock_response = {"data": [device]}

        mock_client = AsyncMock()
        mock_client.get = AsyncMock(return_value=mock_response)
        mock_client.put = AsyncMock(return_value={"data": [device]})
        mock_client.authenticate = AsyncMock()
        mock_client.__aenter__ = AsyncMock(return_value=mock_client)
        mock_client.__aexit__ = AsyncMock(return_value=False)

        with patch("src.tools.ports.UniFiClient") as mock_client_class:
            mock_client_class.return_value = mock_client

            result = await set_port_poe_mode(
                "default", DEVICE_ID_1, 1, "auto", mock_settings, confirm=True
            )

            assert result["success"] is True
            assert result["poe_mode"] == "auto"

    @pytest.mark.asyncio
    async def test_set_port_poe_mode_invalid_mode(self, mock_settings):
        from src.tools.ports import set_port_poe_mode

        with pytest.raises(ValidationError, match="poe_mode"):
            await set_port_poe_mode(
                "default",
                DEVICE_ID_1,
                1,
                "invalid_mode",
                mock_settings,
                confirm=True,
            )

    @pytest.mark.asyncio
    async def test_set_port_poe_mode_off(self, mock_settings):
        from src.tools.ports import set_port_poe_mode

        device = make_device_with_ports(port_count=8)
        mock_response = {"data": [device]}

        mock_client = AsyncMock()
        mock_client.get = AsyncMock(return_value=mock_response)
        mock_client.put = AsyncMock(return_value={"data": [device]})
        mock_client.authenticate = AsyncMock()
        mock_client.__aenter__ = AsyncMock(return_value=mock_client)
        mock_client.__aexit__ = AsyncMock(return_value=False)

        with patch("src.tools.ports.UniFiClient") as mock_client_class:
            mock_client_class.return_value = mock_client

            result = await set_port_poe_mode(
                "default", DEVICE_ID_1, 1, "off", mock_settings, confirm=True
            )

            assert result["success"] is True
            assert result["poe_mode"] == "off"


class TestSetPortVlan:
    @pytest.mark.asyncio
    async def test_set_port_vlan_requires_confirm(self, mock_settings):
        from src.tools.ports import set_port_vlan

        with pytest.raises(ValidationError):
            await set_port_vlan(
                "default",
                DEVICE_ID_1,
                1,
                "network-id-123",
                mock_settings,
            )

    @pytest.mark.asyncio
    async def test_set_port_vlan_dry_run(self, mock_settings):
        from src.tools.ports import set_port_vlan

        device = make_device_with_ports(port_count=8)
        mock_response = {"data": [device]}

        with patch("src.tools.ports.UniFiClient") as mock_client_class:
            mock_client_class.return_value = create_mock_client(mock_response)

            result = await set_port_vlan(
                "default",
                DEVICE_ID_1,
                1,
                "network-id-123",
                mock_settings,
                confirm=True,
                dry_run=True,
            )

            assert result["dry_run"] is True
            assert "would_set_vlan" in result

    @pytest.mark.asyncio
    async def test_set_port_vlan_success(self, mock_settings):
        from src.tools.ports import set_port_vlan

        device = make_device_with_ports(port_count=8)
        mock_response = {"data": [device]}

        mock_client = AsyncMock()
        mock_client.get = AsyncMock(return_value=mock_response)
        mock_client.put = AsyncMock(return_value={"data": [device]})
        mock_client.authenticate = AsyncMock()
        mock_client.__aenter__ = AsyncMock(return_value=mock_client)
        mock_client.__aexit__ = AsyncMock(return_value=False)

        with patch("src.tools.ports.UniFiClient") as mock_client_class:
            mock_client_class.return_value = mock_client

            result = await set_port_vlan(
                "default",
                DEVICE_ID_1,
                1,
                "network-id-123",
                mock_settings,
                confirm=True,
            )

            assert result["success"] is True
            assert result["native_vlan_id"] == "network-id-123"

    @pytest.mark.asyncio
    async def test_set_port_vlan_with_tagged_vlans(self, mock_settings):
        from src.tools.ports import set_port_vlan

        device = make_device_with_ports(port_count=8)
        mock_response = {"data": [device]}

        mock_client = AsyncMock()
        mock_client.get = AsyncMock(return_value=mock_response)
        mock_client.put = AsyncMock(return_value={"data": [device]})
        mock_client.authenticate = AsyncMock()
        mock_client.__aenter__ = AsyncMock(return_value=mock_client)
        mock_client.__aexit__ = AsyncMock(return_value=False)

        with patch("src.tools.ports.UniFiClient") as mock_client_class:
            mock_client_class.return_value = mock_client

            result = await set_port_vlan(
                "default",
                DEVICE_ID_1,
                1,
                "network-id-123",
                mock_settings,
                tagged_vlan_ids=["network-id-200", "network-id-300"],
                confirm=True,
            )

            assert result["success"] is True

    @pytest.mark.asyncio
    async def test_set_port_vlan_device_not_found(self, mock_settings):
        from src.tools.ports import set_port_vlan

        mock_response = {"data": []}

        with patch("src.tools.ports.UniFiClient") as mock_client_class:
            mock_client_class.return_value = create_mock_client(mock_response)

            with pytest.raises(ResourceNotFoundError, match="device"):
                await set_port_vlan(
                    "default",
                    DEVICE_ID_1,
                    1,
                    "network-id-123",
                    mock_settings,
                    confirm=True,
                )
