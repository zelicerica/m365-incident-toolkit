"""Canonical evidence model used across Microsoft 365 data sources."""

from dataclasses import dataclass, field
from datetime import datetime, timezone
from typing import Any


def parse_timestamp(value: str | datetime) -> datetime:
    if isinstance(value, datetime):
        parsed = value
    else:
        parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
    if parsed.tzinfo is None:
        parsed = parsed.replace(tzinfo=timezone.utc)
    return parsed.astimezone(timezone.utc)


@dataclass(frozen=True, slots=True)
class Event:
    timestamp: datetime
    source: str
    operation: str
    user_id: str | None = None
    session_id: str | None = None
    token_id: str | None = None
    device_id: str | None = None
    ip_address: str | None = None
    application: str | None = None
    resource: str | None = None
    record_id: str | None = None
    correlation_id: str | None = None
    actor_type: str | None = None
    result: str | None = None
    target_ids: tuple[str, ...] = ()
    modified_properties: tuple[dict[str, Any], ...] = ()
    raw: dict[str, Any] = field(default_factory=dict, compare=False, repr=False)

    def __post_init__(self) -> None:
        object.__setattr__(self, "timestamp", parse_timestamp(self.timestamp))


@dataclass(frozen=True, slots=True)
class Finding:
    rule_id: str
    title: str
    severity: str
    event_ids: tuple[str, ...]
    explanation: str
