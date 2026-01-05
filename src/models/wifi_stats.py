"""WiFi statistics and connectivity models for UniFi API."""

from enum import Enum

from pydantic import BaseModel, ConfigDict, Field


class RadioBand(str, Enum):
    """WiFi radio band options."""

    BAND_2G = "2g"
    BAND_5G = "5g"
    BAND_6G = "6g"
    ALL = "all"


class ConnectivityStatus(str, Enum):
    """WiFi connectivity status options."""

    EXCELLENT = "excellent"
    GOOD = "good"
    FAIR = "fair"
    POOR = "poor"
    UNKNOWN = "unknown"


class APRadioStats(BaseModel):
    """Per-radio statistics for an access point."""

    model_config = ConfigDict(populate_by_name=True, extra="allow")

    radio: str = Field(..., description="Radio band (2g, 5g, 6g)")
    channel: int | None = Field(None, description="Current channel")
    channel_width: int | None = Field(
        None, alias="channelWidth", description="Channel width in MHz"
    )
    tx_power: int | None = Field(None, alias="txPower", description="Transmit power in dBm")
    noise_floor: int | None = Field(None, alias="noiseFloor", description="Noise floor in dBm")
    utilization: float | None = Field(None, description="Channel utilization percentage")
    client_count: int = Field(0, alias="clientCount", description="Number of connected clients")
    satisfaction: float | None = Field(None, description="Client satisfaction score (0-100)")


class APStats(BaseModel):
    """Per-access point WiFi statistics."""

    model_config = ConfigDict(populate_by_name=True, extra="allow")

    mac: str = Field(..., description="AP MAC address")
    name: str | None = Field(None, description="AP name")
    model: str | None = Field(None, description="AP model")
    radios: list[APRadioStats] = Field(default_factory=list, description="Per-radio statistics")
    total_clients: int = Field(0, alias="totalClients", description="Total connected clients")
    tx_bytes: int = Field(0, alias="txBytes", description="Total transmitted bytes")
    rx_bytes: int = Field(0, alias="rxBytes", description="Total received bytes")
    tx_packets: int = Field(0, alias="txPackets", description="Total transmitted packets")
    rx_packets: int = Field(0, alias="rxPackets", description="Total received packets")
    tx_retries: int = Field(0, alias="txRetries", description="Total transmit retries")
    uptime: int | None = Field(None, description="AP uptime in seconds")


class WiFiAPStatsResponse(BaseModel):
    """Response from /wifi-stats/aps endpoint."""

    model_config = ConfigDict(populate_by_name=True, extra="allow")

    aps: list[APStats] = Field(default_factory=list, description="List of AP statistics")
    time_start: int | None = Field(
        None, alias="timeStart", description="Query start timestamp (ms)"
    )
    time_end: int | None = Field(None, alias="timeEnd", description="Query end timestamp (ms)")


class WiFiClientStats(BaseModel):
    """Per-client WiFi statistics."""

    model_config = ConfigDict(populate_by_name=True, extra="allow")

    mac: str = Field(..., description="Client MAC address")
    hostname: str | None = Field(None, description="Client hostname")
    ip: str | None = Field(None, description="Client IP address")
    ap_mac: str | None = Field(None, alias="apMac", description="Connected AP MAC address")
    radio: str | None = Field(None, description="Connected radio band")
    channel: int | None = Field(None, description="Connected channel")
    rssi: int | None = Field(None, description="Signal strength in dBm")
    noise: int | None = Field(None, description="Noise floor in dBm")
    snr: int | None = Field(None, description="Signal-to-noise ratio in dB")
    tx_rate: int | None = Field(None, alias="txRate", description="TX rate in Kbps")
    rx_rate: int | None = Field(None, alias="rxRate", description="RX rate in Kbps")
    tx_bytes: int = Field(0, alias="txBytes", description="Transmitted bytes")
    rx_bytes: int = Field(0, alias="rxBytes", description="Received bytes")
    satisfaction: float | None = Field(None, description="Client satisfaction score (0-100)")
    uptime: int | None = Field(None, description="Connection uptime in seconds")


class ConnectivityMetric(BaseModel):
    """WiFi connectivity metric data point."""

    model_config = ConfigDict(populate_by_name=True, extra="allow")

    timestamp: int = Field(..., description="Metric timestamp in milliseconds")
    success_rate: float = Field(
        0, alias="successRate", description="Connection success rate (0-100)"
    )
    latency_ms: float | None = Field(None, alias="latencyMs", description="Average latency in ms")
    client_count: int = Field(0, alias="clientCount", description="Number of clients")
    satisfaction: float | None = Field(None, description="Average client satisfaction")


class APConnectivity(BaseModel):
    """Per-AP connectivity metrics."""

    model_config = ConfigDict(populate_by_name=True, extra="allow")

    ap_mac: str = Field(..., alias="apMac", description="AP MAC address")
    ap_name: str | None = Field(None, alias="apName", description="AP name")
    metrics: list[ConnectivityMetric] = Field(
        default_factory=list, description="Time-series metrics"
    )
    avg_success_rate: float = Field(0, alias="avgSuccessRate", description="Average success rate")
    avg_latency_ms: float | None = Field(None, alias="avgLatencyMs", description="Average latency")
    total_clients: int = Field(0, alias="totalClients", description="Total unique clients")


class WiFiConnectivityResponse(BaseModel):
    """Response from /wifi-connectivity endpoint."""

    model_config = ConfigDict(populate_by_name=True, extra="allow")

    aps: list[APConnectivity] = Field(default_factory=list, description="Per-AP connectivity data")
    time_start: int | None = Field(
        None, alias="timeStart", description="Query start timestamp (ms)"
    )
    time_end: int | None = Field(None, alias="timeEnd", description="Query end timestamp (ms)")
    radio_band: str | None = Field(None, alias="radioBand", description="Filtered radio band")
    overall_success_rate: float = Field(
        0, alias="overallSuccessRate", description="Overall success rate"
    )


class WiFiStatsDetail(BaseModel):
    """Detailed WiFi statistics entry."""

    model_config = ConfigDict(populate_by_name=True, extra="allow")

    timestamp: int = Field(..., description="Statistics timestamp in milliseconds")
    ap_mac: str = Field(..., alias="apMac", description="AP MAC address")
    radio: str | None = Field(None, description="Radio band")
    channel: int | None = Field(None, description="Channel")
    channel_width: int | None = Field(
        None, alias="channelWidth", description="Channel width in MHz"
    )
    client_count: int = Field(0, alias="clientCount", description="Connected clients")
    tx_bytes: int = Field(0, alias="txBytes", description="Transmitted bytes")
    rx_bytes: int = Field(0, alias="rxBytes", description="Received bytes")
    tx_retries: int = Field(0, alias="txRetries", description="Transmit retries")
    utilization: float | None = Field(None, description="Channel utilization")
    interference: float | None = Field(None, description="Interference level")


class WiFiStatsDetailsResponse(BaseModel):
    """Response from /wifi-stats/details endpoint."""

    model_config = ConfigDict(populate_by_name=True, extra="allow")

    details: list[WiFiStatsDetail] = Field(default_factory=list, description="Detailed statistics")
    time_start: int | None = Field(
        None, alias="timeStart", description="Query start timestamp (ms)"
    )
    time_end: int | None = Field(None, alias="timeEnd", description="Query end timestamp (ms)")
    ap_mac: str | None = Field(None, alias="apMac", description="Filtered AP MAC")


class WiFiHealthSummary(BaseModel):
    """Aggregated WiFi health summary for a site."""

    model_config = ConfigDict(populate_by_name=True, extra="allow")

    total_aps: int = Field(0, alias="totalAPs", description="Total access points")
    online_aps: int = Field(0, alias="onlineAPs", description="Online access points")
    total_clients: int = Field(0, alias="totalClients", description="Total wireless clients")
    avg_satisfaction: float | None = Field(
        None, alias="avgSatisfaction", description="Average satisfaction"
    )
    avg_success_rate: float | None = Field(
        None, alias="avgSuccessRate", description="Average connection success rate"
    )
    clients_2g: int = Field(0, alias="clients2g", description="Clients on 2.4GHz")
    clients_5g: int = Field(0, alias="clients5g", description="Clients on 5GHz")
    clients_6g: int = Field(0, alias="clients6g", description="Clients on 6GHz")

    @property
    def status(self) -> ConnectivityStatus:
        """Determine overall WiFi health status based on metrics."""
        if self.avg_satisfaction is None:
            return ConnectivityStatus.UNKNOWN
        if self.avg_satisfaction >= 90:
            return ConnectivityStatus.EXCELLENT
        if self.avg_satisfaction >= 75:
            return ConnectivityStatus.GOOD
        if self.avg_satisfaction >= 50:
            return ConnectivityStatus.FAIR
        return ConnectivityStatus.POOR
