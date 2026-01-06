"""Data models for UniFi MCP Server."""

from .acl import ACLRule
from .backup import (
    BackupMetadata,
    BackupOperation,
    BackupSchedule,
    BackupStatus,
    BackupType,
    BackupValidationResult,
    RestoreOperation,
    RestoreStatus,
)
from .client import Client
from .device import Device
from .dpi import Country, DPIApplication, DPICategory
from .firewall_zone import FirewallZone
from .network import Network
from .port import (
    MACTableEntry,
    PoEMode,
    PortAnomaly,
    PortEntry,
    PortForwardMode,
    PortMediaType,
    PortOperationMode,
    PortProfile,
    PortStatistics,
)
from .radius import RADIUSProfile
from .reference_data import DeviceTag
from .site import Site
from .site_manager import (
    CrossSiteStatistics,
    InternetHealthMetrics,
    SiteHealthSummary,
    VantagePoint,
)
from .traffic_flow import FlowRisk, FlowStatistics, FlowView, TrafficFlow
from .traffic_matching_list import (
    TrafficMatchingList,
    TrafficMatchingListCreate,
    TrafficMatchingListType,
    TrafficMatchingListUpdate,
)
from .voucher import Voucher
from .vpn import VPNServer, VPNTunnel
from .wan import WANConnection
from .zbf_matrix import ApplicationBlockRule, ZoneNetworkAssignment, ZonePolicy, ZonePolicyMatrix

__all__ = [
    "Site",
    "Device",
    "Client",
    "Network",
    "ACLRule",
    "Voucher",
    "FirewallZone",
    "WANConnection",
    "DPICategory",
    "DPIApplication",
    "Country",
    "ZonePolicyMatrix",
    "ZonePolicy",
    "ApplicationBlockRule",
    "ZoneNetworkAssignment",
    "TrafficFlow",
    "FlowStatistics",
    "FlowRisk",
    "FlowView",
    "TrafficMatchingList",
    "TrafficMatchingListCreate",
    "TrafficMatchingListUpdate",
    "TrafficMatchingListType",
    "VPNTunnel",
    "VPNServer",
    "RADIUSProfile",
    "DeviceTag",
    "SiteHealthSummary",
    "InternetHealthMetrics",
    "CrossSiteStatistics",
    "VantagePoint",
    "BackupMetadata",
    "BackupOperation",
    "BackupSchedule",
    "BackupStatus",
    "BackupType",
    "BackupValidationResult",
    "RestoreOperation",
    "RestoreStatus",
    "LogCategory",
    "LogSeverity",
    "LogStatus",
    "SettingPreference",
    "SystemLogEventParameter",
    "SystemLogEntry",
    "SystemLogCount",
    "SystemLogCountResponse",
    "AlertEventSetting",
    "SystemLogSettings",
    "SystemLogEntryList",
    "ContentCategory",
    "ContentFilteringAction",
    "BlockedCategory",
    "ContentFilteringProfile",
    "ContentFilteringConfig",
    "ContentFilteringUpdate",
    "ContentCategoryInfo",
    "RadioBand",
    "ConnectivityStatus",
    "APRadioStats",
    "APStats",
    "WiFiAPStatsResponse",
    "WiFiClientStats",
    "ConnectivityMetric",
    "APConnectivity",
    "WiFiConnectivityResponse",
    "WiFiStatsDetail",
    "WiFiStatsDetailsResponse",
    "WiFiHealthSummary",
    "PortEntry",
    "MACTableEntry",
    "PortAnomaly",
    "PortStatistics",
    "PortProfile",
    "PortMediaType",
    "PortOperationMode",
    "PortForwardMode",
    "PoEMode",
]
