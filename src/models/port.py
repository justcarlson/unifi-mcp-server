"""Port data models for UniFi switch/device port management."""

from enum import Enum

from pydantic import BaseModel, ConfigDict, Field, computed_field


class PortMediaType(str, Enum):
    """Port media types."""

    GE = "GE"
    SFP = "SFP"
    SFP_PLUS = "SFP+"
    TWO_POINT_FIVE_GE = "2.5GE"


class PortOperationMode(str, Enum):
    """Port operation modes."""

    SWITCH = "switch"
    MIRROR = "mirror"
    AGGREGATE = "aggregate"


class PortForwardMode(str, Enum):
    """Port forwarding modes."""

    ALL = "all"
    DISABLED = "disabled"
    CUSTOMIZE = "customize"


class PoEMode(str, Enum):
    """PoE (Power over Ethernet) modes."""

    OFF = "off"
    AUTO = "auto"
    PASV24 = "pasv24"


class PortEntry(BaseModel):
    """Individual port on a UniFi device."""

    model_config = ConfigDict(populate_by_name=True, extra="allow")

    port_idx: int = Field(..., description="Port index (1-based)")
    ifname: str | None = Field(None, description="Interface name (eth0, eth1...)")
    mac: str | None = Field(None, description="Port MAC address")
    name: str | None = Field(None, description="Port display name")

    media: str = Field(..., description="Media type: GE, SFP, SFP+, 2.5GE")
    speed: int = Field(0, description="Current speed in Mbps")
    speed_caps: int = Field(0, description="Speed capabilities bitmask")
    full_duplex: bool = Field(False, description="Full duplex mode")
    autoneg: bool = Field(True, description="Auto-negotiation enabled")

    up: bool = Field(False, description="Port link status")
    enable: bool = Field(True, description="Port enabled")
    is_uplink: bool = Field(False, description="Uplink port flag")

    port_poe: bool = Field(False, description="Port has PoE capability")
    poe_caps: int = Field(0, description="PoE capabilities (0=none, 1=PoE, 3=PoE+)")
    poe_enable: bool = Field(False, description="PoE enabled")
    poe_mode: str | None = Field(None, description="PoE mode: off, auto, pasv24")
    poe_power: str | None = Field(None, description="Current PoE power draw")

    sfp_found: bool = Field(False, description="SFP module detected")

    op_mode: str = Field("switch", description="Operation mode: switch, mirror, aggregate")
    forward: str = Field("all", description="Forward mode: all, disabled, customize")
    native_networkconf_id: str | None = Field(None, description="Native VLAN network ID")
    tagged_vlan_mgmt: str | None = Field(
        None, description="Tagged VLAN management: auto, block_all, allow_all, custom"
    )
    network_name: str | None = Field(None, description="Associated network name")
    isolation: bool = Field(False, description="Port isolation enabled")

    rx_bytes: int = Field(0, description="Received bytes")
    tx_bytes: int = Field(0, description="Transmitted bytes")
    rx_packets: int = Field(0, description="Received packets")
    tx_packets: int = Field(0, description="Transmitted packets")
    rx_broadcast: int = Field(0, description="Received broadcast packets")
    tx_broadcast: int = Field(0, description="Transmitted broadcast packets")
    rx_multicast: int = Field(0, description="Received multicast packets")
    tx_multicast: int = Field(0, description="Transmitted multicast packets")
    rx_dropped: int = Field(0, description="Dropped received packets")
    tx_dropped: int = Field(0, description="Dropped transmitted packets")
    rx_errors: int = Field(0, description="Receive errors")
    tx_errors: int = Field(0, description="Transmit errors")

    rx_rate: float | None = Field(None, alias="rx_bytes-r", description="RX rate bytes/sec")
    tx_rate: float | None = Field(None, alias="tx_bytes-r", description="TX rate bytes/sec")
    bytes_rate: float | None = Field(None, alias="bytes-r", description="Total rate bytes/sec")
    rx_rate_max: float | None = Field(None, alias="rx_rate-max", description="Max RX rate")
    tx_rate_max: float | None = Field(None, alias="tx_rate-max", description="Max TX rate")

    stp_state: str | None = Field(None, description="STP state: forwarding, blocking, disabled")
    stp_pathcost: int | None = Field(None, description="STP path cost")
    stp_port_mode: bool | None = Field(
        None, alias="stpport_mode", description="STP port mode enabled"
    )

    jumbo: bool = Field(False, description="Jumbo frames enabled")
    flowctrl_rx: bool = Field(False, description="Flow control RX enabled")
    flowctrl_tx: bool = Field(False, description="Flow control TX enabled")
    port_security_enabled: bool = Field(False, description="Port security enabled")
    port_security_mac_address: list[str] = Field(default_factory=list)
    stormctrl_bcast_enabled: bool = Field(False, description="Broadcast storm control")
    stormctrl_mcast_enabled: bool = Field(False, description="Multicast storm control")
    stormctrl_ucast_enabled: bool = Field(False, description="Unicast storm control")
    stormctrl_bcast_rate: int = Field(100, description="Broadcast storm control rate %")
    stormctrl_mcast_rate: int = Field(100, description="Multicast storm control rate %")
    stormctrl_ucast_rate: int = Field(100, description="Unicast storm control rate %")
    lldpmed_enabled: bool | None = Field(None, description="LLDP-MED enabled")

    mac_table_count: int = Field(0, description="Number of MACs learned")
    link_down_count: int | None = Field(None, description="Link down events")
    last_connection: dict | None = Field(None, description="Last connected device info")

    satisfaction: int | None = Field(None, description="Port satisfaction score 0-100")
    satisfaction_reason: int | None = Field(None, description="Reason code for satisfaction")
    custom_anomalies: int = Field(0, description="Number of anomalies detected")

    aggregated_by: bool | str = Field(False, description="Aggregation group if aggregated")


class MACTableEntry(BaseModel):
    """MAC address learned on a port."""

    model_config = ConfigDict(populate_by_name=True, extra="allow")

    mac: str = Field(..., description="MAC address")
    vlan: int = Field(..., description="VLAN ID")
    age: int = Field(0, description="Age in seconds")


class PortAnomaly(BaseModel):
    """AI-detected port anomaly."""

    model_config = ConfigDict(populate_by_name=True, extra="allow")

    device_mac: str = Field(..., description="Device MAC")
    port_idx: int = Field(..., description="Port index")
    anomaly_type: str = Field(..., description="Type of anomaly")
    score: int = Field(0, description="Anomaly score 0-100")
    timestamp: int = Field(..., description="Detection timestamp")


class PortStatistics(BaseModel):
    """Aggregated port statistics for monitoring."""

    model_config = ConfigDict(populate_by_name=True, extra="allow")

    port_idx: int = Field(..., description="Port index")
    device_mac: str = Field(..., description="Device MAC address")

    rx_bytes: int = Field(0, description="Received bytes")
    tx_bytes: int = Field(0, description="Transmitted bytes")
    rx_packets: int = Field(0, description="Received packets")
    tx_packets: int = Field(0, description="Transmitted packets")
    rx_rate: float = Field(0, description="RX rate bytes/sec")
    tx_rate: float = Field(0, description="TX rate bytes/sec")
    rx_errors: int = Field(0, description="Receive errors")
    tx_errors: int = Field(0, description="Transmit errors")
    rx_dropped: int = Field(0, description="Dropped received packets")
    tx_dropped: int = Field(0, description="Dropped transmitted packets")

    @computed_field  # type: ignore[prop-decorator]
    @property
    def total_bytes(self) -> int:
        return self.rx_bytes + self.tx_bytes

    @computed_field  # type: ignore[prop-decorator]
    @property
    def total_packets(self) -> int:
        return self.rx_packets + self.tx_packets


class PortProfile(BaseModel):
    """Port configuration profile."""

    model_config = ConfigDict(populate_by_name=True, extra="allow")

    id: str = Field(..., alias="_id", description="Profile ID")
    name: str = Field(..., description="Profile name")
    site_id: str = Field(..., description="Site ID")
    native_networkconf_id: str | None = Field(None, description="Native VLAN network ID")
    poe_mode: str | None = Field(None, description="PoE mode")
    speed: int | None = Field(None, description="Port speed")
    full_duplex: bool | None = Field(None, description="Full duplex mode")
    autoneg: bool | None = Field(None, description="Auto-negotiation")
    isolation: bool | None = Field(None, description="Port isolation")
