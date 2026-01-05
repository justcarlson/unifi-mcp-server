"""Alarm and alert management models for UniFi API."""

from enum import Enum

from pydantic import BaseModel, ConfigDict, Field


class AlarmSeverity(str, Enum):
    """Alarm severity levels."""

    CRITICAL = "critical"
    WARNING = "warning"
    INFO = "info"


class AlarmStatus(str, Enum):
    """Alarm status options."""

    ACTIVE = "active"
    ACKNOWLEDGED = "acknowledged"
    RESOLVED = "resolved"


class AlarmScope(str, Enum):
    """Alarm scope types."""

    SITE = "site"
    DEVICE = "device"
    CLIENT = "client"


class AlarmCategory(str, Enum):
    """Alarm category types."""

    CONNECTIVITY = "connectivity"
    PERFORMANCE = "performance"
    SECURITY = "security"
    HARDWARE = "hardware"
    CONFIGURATION = "configuration"


class Alarm(BaseModel):
    """Individual alarm entry."""

    model_config = ConfigDict(populate_by_name=True, extra="allow")

    id: str = Field(..., alias="_id", description="Alarm unique identifier")
    key: str = Field(..., description="Alarm type key")
    severity: str = Field(..., description="Alarm severity (critical, warning, info)")
    status: str = Field("active", description="Alarm status")
    message: str = Field(..., description="Alarm message")
    timestamp: int = Field(..., description="Alarm timestamp in milliseconds")
    site_id: str | None = Field(None, alias="siteId", description="Associated site ID")
    device_mac: str | None = Field(None, alias="deviceMac", description="Associated device MAC")
    client_mac: str | None = Field(None, alias="clientMac", description="Associated client MAC")
    acknowledged: bool = Field(False, description="Whether alarm is acknowledged")
    acknowledged_at: int | None = Field(
        None, alias="acknowledgedAt", description="Acknowledgment timestamp"
    )
    acknowledged_by: str | None = Field(
        None, alias="acknowledgedBy", description="User who acknowledged"
    )
    resolved: bool = Field(False, description="Whether alarm is resolved")
    resolved_at: int | None = Field(None, alias="resolvedAt", description="Resolution timestamp")
    details: dict | None = Field(None, description="Additional alarm details")


class AlarmScopeSettings(BaseModel):
    """Alarm settings for a specific scope (site, device, client)."""

    model_config = ConfigDict(populate_by_name=True, extra="allow")

    scope: str = Field(..., description="Scope type (site, device, client)")
    enabled: bool = Field(True, description="Whether alarms are enabled for this scope")
    notification_email: bool = Field(
        False, alias="notificationEmail", description="Email notifications"
    )
    notification_push: bool = Field(
        False, alias="notificationPush", description="Push notifications"
    )
    thresholds: dict | None = Field(None, description="Threshold configurations")


class AlarmManifestEntry(BaseModel):
    """Alarm type definition from manifest."""

    model_config = ConfigDict(populate_by_name=True, extra="allow")

    key: str = Field(..., description="Alarm type key")
    name: str = Field(..., description="Display name")
    description: str | None = Field(None, description="Alarm description")
    severity: str = Field(..., description="Default severity")
    category: str | None = Field(None, description="Alarm category")
    configurable: bool = Field(True, description="Whether thresholds are configurable")


class AlarmManifest(BaseModel):
    """Alarm type manifest containing all available alarm definitions."""

    model_config = ConfigDict(populate_by_name=True, extra="allow")

    alarms: list[AlarmManifestEntry] = Field(
        default_factory=list, description="List of alarm definitions"
    )
    version: str | None = Field(None, description="Manifest version")


class AlarmListResponse(BaseModel):
    """Response from alarm list endpoints."""

    model_config = ConfigDict(populate_by_name=True, extra="allow")

    alarms: list[Alarm] = Field(default_factory=list, description="List of alarms")
    total: int = Field(0, description="Total alarm count")
    active_count: int = Field(0, alias="activeCount", description="Active alarm count")
    critical_count: int = Field(0, alias="criticalCount", description="Critical alarm count")
    warning_count: int = Field(0, alias="warningCount", description="Warning alarm count")


class AlarmSummary(BaseModel):
    """Aggregated alarm summary for a site."""

    model_config = ConfigDict(populate_by_name=True, extra="allow")

    site_id: str = Field(..., alias="siteId", description="Site identifier")
    total_alarms: int = Field(0, alias="totalAlarms", description="Total alarm count")
    active_alarms: int = Field(0, alias="activeAlarms", description="Active alarm count")
    critical_alarms: int = Field(0, alias="criticalAlarms", description="Critical alarm count")
    warning_alarms: int = Field(0, alias="warningAlarms", description="Warning alarm count")
    acknowledged_alarms: int = Field(
        0, alias="acknowledgedAlarms", description="Acknowledged count"
    )
    device_alarms: int = Field(0, alias="deviceAlarms", description="Device-related alarms")
    client_alarms: int = Field(0, alias="clientAlarms", description="Client-related alarms")
    connectivity_alarms: int = Field(
        0, alias="connectivityAlarms", description="Connectivity alarms"
    )
    oldest_active: int | None = Field(
        None, alias="oldestActive", description="Oldest active alarm timestamp"
    )


class AlarmAcknowledgement(BaseModel):
    """Alarm acknowledgement request/response."""

    model_config = ConfigDict(populate_by_name=True, extra="allow")

    alarm_id: str = Field(..., alias="alarmId", description="Alarm ID to acknowledge")
    acknowledged: bool = Field(True, description="Acknowledgement status")
    note: str | None = Field(None, description="Acknowledgement note")
    timestamp: int | None = Field(None, description="Acknowledgement timestamp")
