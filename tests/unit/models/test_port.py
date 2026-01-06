"""Unit tests for port data models.

Tests follow TDD workflow - all tests written before implementation.
"""

import pytest
from pydantic import ValidationError


class TestPortEntry:
    """Tests for PortEntry model."""

    def test_port_entry_from_api_response_minimal(self):
        """Test PortEntry parses minimal API response."""
        from src.models.port import PortEntry

        data = {
            "port_idx": 1,
            "media": "GE",
        }
        port = PortEntry(**data)
        assert port.port_idx == 1
        assert port.media == "GE"

    def test_port_entry_from_api_response_full(self):
        """Test PortEntry parses full API response correctly."""
        from src.models.port import PortEntry

        data = {
            "port_idx": 1,
            "ifname": "eth0",
            "media": "GE",
            "port_poe": True,
            "poe_caps": 3,
            "speed_caps": 1048623,
            "op_mode": "switch",
            "forward": "all",
            "poe_mode": "auto",
            "autoneg": True,
            "enable": True,
            "full_duplex": True,
            "is_uplink": False,
            "mac": "e4:38:83:91:6d:2d",
            "name": "Ethernet Switch",
            "speed": 1000,
            "up": True,
            "rx_bytes": 19550144643807,
            "tx_bytes": 17022665551152,
            "native_networkconf_id": "6507f744e35fa70a9663d80e",
            "sfp_found": False,
            "satisfaction": 100,
        }
        port = PortEntry(**data)
        assert port.port_idx == 1
        assert port.ifname == "eth0"
        assert port.media == "GE"
        assert port.port_poe is True
        assert port.poe_caps == 3
        assert port.speed == 1000
        assert port.up is True
        assert port.rx_bytes == 19550144643807
        assert port.tx_bytes == 17022665551152
        assert port.satisfaction == 100
        assert port.name == "Ethernet Switch"

    def test_port_entry_sfp_plus_port(self):
        """Test PortEntry for SFP+ port type."""
        from src.models.port import PortEntry

        data = {
            "port_idx": 10,
            "ifname": "eth9",
            "media": "SFP+",
            "port_poe": False,
            "speed_caps": 1048864,
            "op_mode": "switch",
            "forward": "disabled",
            "autoneg": True,
            "enable": False,
            "sfp_found": False,
            "speed": 10,
            "up": False,
            "name": "SFP+ 1",
            "tagged_vlan_mgmt": "block_all",
        }
        port = PortEntry(**data)
        assert port.media == "SFP+"
        assert port.sfp_found is False
        assert port.enable is False
        assert port.tagged_vlan_mgmt == "block_all"

    def test_port_entry_with_rate_stats(self):
        """Test PortEntry parses rate statistics with aliases."""
        from src.models.port import PortEntry

        data = {
            "port_idx": 1,
            "media": "GE",
            "rx_bytes-r": 125000,
            "tx_bytes-r": 62500,
            "bytes-r": 187500,
            "rx_rate-max": 1000000000,
            "tx_rate-max": 1000000000,
        }
        port = PortEntry(**data)
        assert port.rx_rate == 125000
        assert port.tx_rate == 62500
        assert port.bytes_rate == 187500
        assert port.rx_rate_max == 1000000000
        assert port.tx_rate_max == 1000000000

    def test_port_entry_with_float_rate_stats(self):
        """Test PortEntry accepts float rate values from live API."""
        from src.models.port import PortEntry

        data = {
            "port_idx": 1,
            "media": "GE",
            "rx_bytes-r": 1933.1365460515406,
            "tx_bytes-r": 2270.272959437498,
            "bytes-r": 4203.409505489039,
        }
        port = PortEntry(**data)
        assert port.rx_rate == pytest.approx(1933.14, rel=0.01)
        assert port.tx_rate == pytest.approx(2270.27, rel=0.01)
        assert port.bytes_rate == pytest.approx(4203.41, rel=0.01)

    def test_port_entry_with_stp_config(self):
        """Test PortEntry with Spanning Tree Protocol fields."""
        from src.models.port import PortEntry

        data = {
            "port_idx": 1,
            "media": "GE",
            "stp_state": "forwarding",
            "stp_pathcost": 4,
            "stpport_mode": True,
        }
        port = PortEntry(**data)
        assert port.stp_state == "forwarding"
        assert port.stp_pathcost == 4
        assert port.stp_port_mode is True

    def test_port_entry_with_storm_control(self):
        """Test PortEntry with storm control settings."""
        from src.models.port import PortEntry

        data = {
            "port_idx": 1,
            "media": "GE",
            "stormctrl_bcast_enabled": True,
            "stormctrl_mcast_enabled": True,
            "stormctrl_ucast_enabled": False,
            "stormctrl_bcast_rate": 50,
            "stormctrl_mcast_rate": 50,
            "stormctrl_ucast_rate": 100,
        }
        port = PortEntry(**data)
        assert port.stormctrl_bcast_enabled is True
        assert port.stormctrl_mcast_enabled is True
        assert port.stormctrl_ucast_enabled is False
        assert port.stormctrl_bcast_rate == 50

    def test_port_entry_with_port_security(self):
        """Test PortEntry with port security settings."""
        from src.models.port import PortEntry

        data = {
            "port_idx": 1,
            "media": "GE",
            "port_security_enabled": True,
            "port_security_mac_address": ["aa:bb:cc:dd:ee:ff", "11:22:33:44:55:66"],
        }
        port = PortEntry(**data)
        assert port.port_security_enabled is True
        assert len(port.port_security_mac_address) == 2
        assert "aa:bb:cc:dd:ee:ff" in port.port_security_mac_address

    def test_port_entry_with_aggregation(self):
        """Test PortEntry with LAG aggregation."""
        from src.models.port import PortEntry

        data = {
            "port_idx": 5,
            "media": "GE",
            "aggregated_by": "lag1",
        }
        port = PortEntry(**data)
        assert port.aggregated_by == "lag1"

    def test_port_entry_with_poe_power(self):
        """Test PortEntry with PoE power draw."""
        from src.models.port import PortEntry

        data = {
            "port_idx": 1,
            "media": "GE",
            "port_poe": True,
            "poe_enable": True,
            "poe_mode": "auto",
            "poe_power": "15.4",
        }
        port = PortEntry(**data)
        assert port.poe_enable is True
        assert port.poe_power == "15.4"

    def test_port_entry_defaults(self):
        """Test PortEntry default values."""
        from src.models.port import PortEntry

        data = {
            "port_idx": 1,
            "media": "GE",
        }
        port = PortEntry(**data)
        assert port.speed == 0
        assert port.full_duplex is False
        assert port.autoneg is True
        assert port.up is False
        assert port.enable is True
        assert port.is_uplink is False
        assert port.port_poe is False
        assert port.sfp_found is False
        assert port.op_mode == "switch"
        assert port.forward == "all"
        assert port.isolation is False
        assert port.rx_bytes == 0
        assert port.tx_bytes == 0
        assert port.jumbo is False

    def test_port_entry_extra_fields_allowed(self):
        """Test PortEntry allows extra fields from API."""
        from src.models.port import PortEntry

        data = {
            "port_idx": 1,
            "media": "GE",
            "some_future_field": "value",
            "another_unknown": 123,
        }
        port = PortEntry(**data)
        assert port.port_idx == 1
        # Should not raise

    def test_port_entry_required_fields(self):
        """Test PortEntry requires port_idx and media."""
        from src.models.port import PortEntry

        with pytest.raises(ValidationError):
            PortEntry()

        with pytest.raises(ValidationError):
            PortEntry(port_idx=1)

        with pytest.raises(ValidationError):
            PortEntry(media="GE")

    def test_port_entry_with_25ge_media(self):
        """Test PortEntry with 2.5GE media type."""
        from src.models.port import PortEntry

        data = {
            "port_idx": 9,
            "media": "2.5GE",
            "speed": 2500,
        }
        port = PortEntry(**data)
        assert port.media == "2.5GE"
        assert port.speed == 2500

    def test_port_entry_error_counters(self):
        """Test PortEntry error and drop counters."""
        from src.models.port import PortEntry

        data = {
            "port_idx": 1,
            "media": "GE",
            "rx_dropped": 10,
            "tx_dropped": 5,
            "rx_errors": 2,
            "tx_errors": 1,
        }
        port = PortEntry(**data)
        assert port.rx_dropped == 10
        assert port.tx_dropped == 5
        assert port.rx_errors == 2
        assert port.tx_errors == 1

    def test_port_entry_broadcast_multicast_counters(self):
        """Test PortEntry broadcast and multicast counters."""
        from src.models.port import PortEntry

        data = {
            "port_idx": 1,
            "media": "GE",
            "rx_broadcast": 1000,
            "tx_broadcast": 500,
            "rx_multicast": 2000,
            "tx_multicast": 1000,
        }
        port = PortEntry(**data)
        assert port.rx_broadcast == 1000
        assert port.tx_broadcast == 500
        assert port.rx_multicast == 2000
        assert port.tx_multicast == 1000


class TestMACTableEntry:
    """Tests for MACTableEntry model."""

    def test_mac_table_entry_basic(self):
        """Test MACTableEntry parses basic response."""
        from src.models.port import MACTableEntry

        data = {
            "mac": "90:48:6c:f5:bd:e2",
            "vlan": 1,
            "age": 514,
        }
        entry = MACTableEntry(**data)
        assert entry.mac == "90:48:6c:f5:bd:e2"
        assert entry.vlan == 1
        assert entry.age == 514

    def test_mac_table_entry_default_age(self):
        """Test MACTableEntry default age."""
        from src.models.port import MACTableEntry

        data = {
            "mac": "aa:bb:cc:dd:ee:ff",
            "vlan": 100,
        }
        entry = MACTableEntry(**data)
        assert entry.age == 0

    def test_mac_table_entry_required_fields(self):
        """Test MACTableEntry requires mac and vlan."""
        from src.models.port import MACTableEntry

        with pytest.raises(ValidationError):
            MACTableEntry()

        with pytest.raises(ValidationError):
            MACTableEntry(mac="aa:bb:cc:dd:ee:ff")

        with pytest.raises(ValidationError):
            MACTableEntry(vlan=1)


class TestPortAnomaly:
    """Tests for PortAnomaly model."""

    def test_port_anomaly_basic(self):
        """Test PortAnomaly parses basic response."""
        from src.models.port import PortAnomaly

        data = {
            "device_mac": "d8:b3:70:25:ef:27",
            "port_idx": 3,
            "anomaly_type": "high_utilization",
            "score": 85,
            "timestamp": 1704499200,
        }
        anomaly = PortAnomaly(**data)
        assert anomaly.device_mac == "d8:b3:70:25:ef:27"
        assert anomaly.port_idx == 3
        assert anomaly.anomaly_type == "high_utilization"
        assert anomaly.score == 85
        assert anomaly.timestamp == 1704499200

    def test_port_anomaly_default_score(self):
        """Test PortAnomaly default score."""
        from src.models.port import PortAnomaly

        data = {
            "device_mac": "aa:bb:cc:dd:ee:ff",
            "port_idx": 1,
            "anomaly_type": "link_flapping",
            "timestamp": 1704499200,
        }
        anomaly = PortAnomaly(**data)
        assert anomaly.score == 0

    def test_port_anomaly_required_fields(self):
        """Test PortAnomaly requires all core fields."""
        from src.models.port import PortAnomaly

        with pytest.raises(ValidationError):
            PortAnomaly()

        with pytest.raises(ValidationError):
            PortAnomaly(device_mac="aa:bb:cc:dd:ee:ff", port_idx=1)


class TestPortStatistics:
    """Tests for PortStatistics model."""

    def test_port_statistics_basic(self):
        """Test PortStatistics parses derived statistics."""
        from src.models.port import PortStatistics

        data = {
            "port_idx": 1,
            "device_mac": "aa:bb:cc:dd:ee:ff",
            "rx_bytes": 1000000,
            "tx_bytes": 500000,
            "rx_packets": 10000,
            "tx_packets": 5000,
            "rx_rate": 125000,
            "tx_rate": 62500,
        }
        stats = PortStatistics(**data)
        assert stats.port_idx == 1
        assert stats.device_mac == "aa:bb:cc:dd:ee:ff"
        assert stats.rx_bytes == 1000000
        assert stats.tx_bytes == 500000

    def test_port_statistics_computed_total(self):
        """Test PortStatistics computes total bytes."""
        from src.models.port import PortStatistics

        data = {
            "port_idx": 1,
            "device_mac": "aa:bb:cc:dd:ee:ff",
            "rx_bytes": 1000000,
            "tx_bytes": 500000,
        }
        stats = PortStatistics(**data)
        assert stats.total_bytes == 1500000

    def test_port_statistics_computed_packets(self):
        """Test PortStatistics computes total packets."""
        from src.models.port import PortStatistics

        data = {
            "port_idx": 1,
            "device_mac": "aa:bb:cc:dd:ee:ff",
            "rx_packets": 10000,
            "tx_packets": 5000,
        }
        stats = PortStatistics(**data)
        assert stats.total_packets == 15000

    def test_port_statistics_with_errors(self):
        """Test PortStatistics includes error counters."""
        from src.models.port import PortStatistics

        data = {
            "port_idx": 1,
            "device_mac": "aa:bb:cc:dd:ee:ff",
            "rx_errors": 10,
            "tx_errors": 5,
            "rx_dropped": 20,
            "tx_dropped": 10,
        }
        stats = PortStatistics(**data)
        assert stats.rx_errors == 10
        assert stats.tx_errors == 5
        assert stats.rx_dropped == 20
        assert stats.tx_dropped == 10

    def test_port_statistics_defaults(self):
        """Test PortStatistics default values."""
        from src.models.port import PortStatistics

        data = {
            "port_idx": 1,
            "device_mac": "aa:bb:cc:dd:ee:ff",
        }
        stats = PortStatistics(**data)
        assert stats.rx_bytes == 0
        assert stats.tx_bytes == 0
        assert stats.rx_packets == 0
        assert stats.tx_packets == 0
        assert stats.rx_rate == 0
        assert stats.tx_rate == 0

    def test_port_statistics_with_float_rate_values(self):
        """Test PortStatistics handles float rate values from API.

        Regression test: UniFi API returns rate fields as floats (e.g., 37760.41390289201)
        but the model originally expected integers.
        """
        from src.models.port import PortStatistics

        data = {
            "port_idx": 7,
            "device_mac": "d8:b3:70:25:ef:27",
            "rx_bytes": 84588181885,
            "tx_bytes": 2477144665543,
            "rx_packets": 238843799,
            "tx_packets": 1847541236,
            "rx_rate": 37760.41390289201,
            "tx_rate": 1652557.508622977,
            "rx_errors": 0,
            "tx_errors": 0,
            "rx_dropped": 0,
            "tx_dropped": 0,
        }
        stats = PortStatistics(**data)
        assert stats.rx_rate == 37760.41390289201
        assert stats.tx_rate == 1652557.508622977
        assert isinstance(stats.rx_rate, float)
        assert isinstance(stats.tx_rate, float)


class TestPortMediaType:
    """Tests for PortMediaType enum."""

    def test_port_media_type_values(self):
        """Test PortMediaType enum has expected values."""
        from src.models.port import PortMediaType

        assert PortMediaType.GE.value == "GE"
        assert PortMediaType.SFP.value == "SFP"
        assert PortMediaType.SFP_PLUS.value == "SFP+"
        assert PortMediaType.TWO_POINT_FIVE_GE.value == "2.5GE"

    def test_port_media_type_from_string(self):
        """Test PortMediaType can be created from string."""
        from src.models.port import PortMediaType

        assert PortMediaType("GE") == PortMediaType.GE
        assert PortMediaType("SFP+") == PortMediaType.SFP_PLUS


class TestPortOperationMode:
    """Tests for PortOperationMode enum."""

    def test_port_operation_mode_values(self):
        """Test PortOperationMode enum has expected values."""
        from src.models.port import PortOperationMode

        assert PortOperationMode.SWITCH.value == "switch"
        assert PortOperationMode.MIRROR.value == "mirror"
        assert PortOperationMode.AGGREGATE.value == "aggregate"


class TestPortForwardMode:
    """Tests for PortForwardMode enum."""

    def test_port_forward_mode_values(self):
        """Test PortForwardMode enum has expected values."""
        from src.models.port import PortForwardMode

        assert PortForwardMode.ALL.value == "all"
        assert PortForwardMode.DISABLED.value == "disabled"
        assert PortForwardMode.CUSTOMIZE.value == "customize"


class TestPoEMode:
    """Tests for PoEMode enum."""

    def test_poe_mode_values(self):
        """Test PoEMode enum has expected values."""
        from src.models.port import PoEMode

        assert PoEMode.OFF.value == "off"
        assert PoEMode.AUTO.value == "auto"
        assert PoEMode.PASV24.value == "pasv24"


class TestPortProfile:
    """Tests for PortProfile model."""

    def test_port_profile_basic(self):
        """Test PortProfile parses basic profile."""
        from src.models.port import PortProfile

        data = {
            "_id": "profile123",
            "name": "Default",
            "site_id": "default",
        }
        profile = PortProfile(**data)
        assert profile.id == "profile123"
        assert profile.name == "Default"
        assert profile.site_id == "default"

    def test_port_profile_with_settings(self):
        """Test PortProfile with full settings."""
        from src.models.port import PortProfile

        data = {
            "_id": "profile456",
            "name": "Guest Ports",
            "site_id": "default",
            "native_networkconf_id": "net123",
            "poe_mode": "auto",
            "speed": 1000,
            "full_duplex": True,
            "autoneg": True,
            "isolation": True,
        }
        profile = PortProfile(**data)
        assert profile.name == "Guest Ports"
        assert profile.native_networkconf_id == "net123"
        assert profile.poe_mode == "auto"
        assert profile.isolation is True
