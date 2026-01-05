"""Static DNS entry models for UniFi API."""

from pydantic import BaseModel, ConfigDict, Field


class StaticDNSEntry(BaseModel):
    """Static DNS entry for hostname-to-IP mapping."""

    model_config = ConfigDict(populate_by_name=True, extra="allow")

    id: str = Field(..., alias="_id", description="DNS entry unique identifier")
    hostname: str = Field(..., description="Hostname to resolve")
    ip_address: str = Field(..., alias="ipAddress", description="IP address to map to")
    enabled: bool = Field(True, description="Whether entry is active")
    description: str | None = Field(None, description="Optional description")
    site_id: str | None = Field(None, alias="siteId", description="Associated site ID")


class StaticDNSDevice(BaseModel):
    """Device with static DNS capability."""

    model_config = ConfigDict(populate_by_name=True, extra="allow")

    mac: str = Field(..., description="Device MAC address")
    hostname: str | None = Field(None, description="Device hostname")
    ip_address: str | None = Field(None, alias="ipAddress", description="Device IP")
    name: str | None = Field(None, description="Device display name")
    use_fixed_ip: bool = Field(False, alias="useFixedIp", description="Uses fixed IP")


class StaticDNSCreate(BaseModel):
    """Request model for creating a static DNS entry."""

    hostname: str = Field(..., min_length=1, max_length=253, description="Hostname")
    ip_address: str = Field(..., alias="ipAddress", description="IP address")
    enabled: bool = Field(True, description="Whether entry is active")
    description: str | None = Field(None, max_length=256, description="Description")


class StaticDNSListResponse(BaseModel):
    """Response from static DNS list endpoint."""

    model_config = ConfigDict(populate_by_name=True, extra="allow")

    entries: list[StaticDNSEntry] = Field(default_factory=list, description="List of DNS entries")
    total: int = Field(0, description="Total entry count")


class StaticDNSDevicesResponse(BaseModel):
    """Response from static DNS devices endpoint."""

    model_config = ConfigDict(populate_by_name=True, extra="allow")

    devices: list[StaticDNSDevice] = Field(default_factory=list, description="List of devices")
