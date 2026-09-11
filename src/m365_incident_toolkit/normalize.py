"""Normalize exported records without altering the original evidence."""

from collections.abc import Mapping
from typing import Any

from .models import Event


ALIASES: dict[str, tuple[str, ...]] = {
    "timestamp": ("createdDateTime", "CreationTime", "timestamp", "TimeGenerated"),
    "operation": ("operationName", "Operation", "activityDisplayName", "action"),
    "user_id": ("userPrincipalName", "UserId", "userId", "initiatedByUser"),
    "session_id": ("sessionId", "SessionId"),
    "token_id": ("uniqueTokenIdentifier", "UniqueTokenIdentifier", "tokenId"),
    "device_id": ("deviceId", "DeviceId"),
    "ip_address": ("ipAddress", "ClientIP", "clientIp"),
    "application": ("appDisplayName", "ApplicationDisplayName", "clientAppUsed"),
    "resource": ("resourceDisplayName", "ResourceDisplayName", "Workload"),
    "record_id": ("id", "Id", "RecordId", "recordId"),
}


def _first(record: Mapping[str, Any], names: tuple[str, ...]) -> Any:
    for name in names:
        value = record.get(name)
        if value not in (None, ""):
            return value
    return None


def normalize_record(record: Mapping[str, Any], source: str) -> Event:
    values = {field: _first(record, aliases) for field, aliases in ALIASES.items()}
    if values["timestamp"] is None:
        raise ValueError("Record has no recognized timestamp")
    values["operation"] = values["operation"] or "unknown"
    return Event(source=source, raw=dict(record), **values)

