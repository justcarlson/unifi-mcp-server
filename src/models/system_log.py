"""System log models for UniFi MCP Server."""

from enum import Enum

from pydantic import BaseModel, ConfigDict, Field


class LogCategory(str, Enum):
    """System log category types."""

    SECURITY = "SECURITY"
    SYSTEM = "SYSTEM"
    MONITORING = "MONITORING"
    INTERNET = "INTERNET"
    POWER = "POWER"


class LogSeverity(str, Enum):
    """System log severity levels."""

    LOW = "LOW"
    MEDIUM = "MEDIUM"
    HIGH = "HIGH"
    CRITICAL = "CRITICAL"


class LogStatus(str, Enum):
    """System log status types."""

    NEW = "NEW"
    ACKNOWLEDGED = "ACKNOWLEDGED"
    RESOLVED = "RESOLVED"


class SettingPreference(str, Enum):
    """Alert setting preference types."""

    ON = "ON"
    OFF = "OFF"
    CUSTOM = "CUSTOM"


class SystemLogEventParameter(BaseModel):
    """Parameter details embedded in log events."""

    model_config = ConfigDict(populate_by_name=True, extra="allow")

    id: str = Field(..., description="Parameter identifier")
    name: str = Field(..., description="Parameter display name")
    ip: str | None = Field(None, description="IP address if applicable")
    hostname: str | None = Field(None, description="Hostname if applicable")
    device_fingerprint_id: int | None = Field(None, description="Device fingerprint ID")
    fingerprint_source: int | None = Field(None, description="Fingerprint source type")
    not_actionable: bool | None = Field(None, description="Whether parameter is actionable")


class SystemLogEntry(BaseModel):
    """Individual system log entry."""

    model_config = ConfigDict(populate_by_name=True, extra="allow")

    id: str = Field(..., description="Log entry ID")
    category: LogCategory = Field(..., description="Log category")
    subcategory: str = Field(..., description="Log subcategory")
    event: str = Field(..., description="Event type name")
    severity: LogSeverity = Field(..., description="Event severity")
    status: LogStatus = Field(..., description="Event status")
    timestamp: int = Field(..., description="Unix timestamp in milliseconds")
    title_raw: str = Field(..., description="Raw title template")
    message_raw: str = Field(..., description="Raw message template")
    parameters: dict[str, SystemLogEventParameter] = Field(
        default_factory=dict, description="Event parameters"
    )
    show_on_dashboard: bool = Field(False, description="Show on dashboard")
    target: str | None = Field(None, description="Target parameter key")
    type: str | None = Field(None, description="Event type classification")
    key: str | None = Field(None, description="Event key identifier")


class SystemLogCount(BaseModel):
    """Event count aggregation."""

    model_config = ConfigDict(populate_by_name=True, extra="allow")

    name: str = Field(..., description="Event or subcategory name")
    count: int = Field(..., description="Count of events")


class SystemLogCountResponse(BaseModel):
    """Response from /system-log/count endpoint."""

    model_config = ConfigDict(populate_by_name=True, extra="allow")

    events: list[SystemLogCount] = Field(default_factory=list, description="Event counts by type")
    subcategories: list[SystemLogCount] = Field(
        default_factory=list, description="Event counts by subcategory"
    )


class AlertEventSetting(BaseModel):
    """Individual alert event configuration."""

    model_config = ConfigDict(populate_by_name=True, extra="allow")

    category: str = Field(..., description="Alert category")
    subcategory: str = Field(..., description="Alert subcategory")
    label: str = Field(..., description="Human-readable label")
    send_email: bool = Field(False, description="Send email notifications")
    send_mobile_push_notification: bool = Field(False, description="Send mobile push notifications")


class SystemLogSettings(BaseModel):
    """System log settings response."""

    model_config = ConfigDict(populate_by_name=True, extra="allow")

    alert_event_settings: dict[str, AlertEventSetting] = Field(
        default_factory=dict, description="Alert settings by event name"
    )
    setting_preference: SettingPreference = Field(..., description="Global setting preference")


class SystemLogEntryList(BaseModel):
    """Response wrapper for list of system log entries."""

    model_config = ConfigDict(populate_by_name=True, extra="allow")

    data: list[SystemLogEntry] = Field(default_factory=list, description="List of log entries")
