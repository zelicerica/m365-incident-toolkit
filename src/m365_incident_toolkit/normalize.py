"""Normalize exported records without altering the original evidence."""

from collections.abc import Mapping
from typing import Any

from .models import Event


ALIASES: dict[str, tuple[str, ...]] = {
    "timestamp": (
        "createdDateTime", "activityDateTime", "CreationTime", "timestamp", "TimeGenerated"
    ),
    "operation": ("operationName", "Operation", "activityDisplayName", "action"),
    "user_id": ("userPrincipalName", "UserId", "userId", "initiatedByUser"),
    "session_id": ("sessionId", "SessionId"),
    "token_id": ("uniqueTokenIdentifier", "UniqueTokenIdentifier", "tokenId"),
    "device_id": ("deviceId", "DeviceId"),
    "ip_address": ("ipAddress", "ClientIP", "clientIp"),
    "application": ("appDisplayName", "ApplicationDisplayName", "clientAppUsed"),
    "resource": ("resourceDisplayName", "ResourceDisplayName", "Workload"),
    "record_id": ("id", "Id", "RecordId", "recordId"),
    "correlation_id": ("correlationId", "CorrelationId"),
    "result": ("result", "ResultStatus", "status"),
}


def _first(record: Mapping[str, Any], names: tuple[str, ...]) -> Any:
    for name in names:
        value = record.get(name)
        if value not in (None, ""):
            return value
    return None


def normalize_record(record: Mapping[str, Any], source: str) -> Event:
    if source.casefold() in {"entra_audit", "entra_directory_audit", "directory_audit"}:
        return normalize_directory_audit(record, source)
    values = {field: _first(record, aliases) for field, aliases in ALIASES.items()}
    if values["timestamp"] is None:
        raise ValueError("Record has no recognized timestamp")
    values["operation"] = values["operation"] or "unknown"
    return Event(source=source, raw=dict(record), **values)


def normalize_directory_audit(record: Mapping[str, Any], source: str = "entra_audit") -> Event:
    """Normalize a Microsoft Graph directoryAudit object.

    Modified properties remain structured so reports can show old and new values without
    converting them into an ambiguous text field.
    """
    initiated_by = record.get("initiatedBy") or {}
    user = initiated_by.get("user") or {}
    app = initiated_by.get("app") or {}
    actor = user or app
    actor_type = "user" if user else "app" if app else None

    targets = record.get("targetResources") or []
    target_ids: list[str] = []
    changes: list[dict[str, Any]] = []
    resource_names: list[str] = []
    for target in targets:
        target_id = target.get("id")
        if target_id:
            target_ids.append(str(target_id))
        resource_name = target.get("displayName") or target.get("userPrincipalName")
        if resource_name:
            resource_names.append(str(resource_name))
        for change in target.get("modifiedProperties") or []:
            changes.append({
                "target_id": target_id,
                "name": change.get("displayName"),
                "old_value": change.get("oldValue"),
                "new_value": change.get("newValue"),
            })

    timestamp = _first(record, ALIASES["timestamp"])
    if timestamp is None:
        raise ValueError("Directory audit record has no recognized timestamp")
    return Event(
        timestamp=timestamp,
        source=source,
        operation=str(record.get("activityDisplayName") or "unknown"),
        user_id=user.get("userPrincipalName") or actor.get("id"),
        ip_address=user.get("ipAddress"),
        application=app.get("displayName") or record.get("loggedByService"),
        resource=", ".join(resource_names) or None,
        record_id=str(record.get("id")) if record.get("id") else None,
        correlation_id=record.get("correlationId"),
        actor_type=actor_type,
        result=record.get("result"),
        target_ids=tuple(target_ids),
        modified_properties=tuple(changes),
        raw=dict(record),
    )
