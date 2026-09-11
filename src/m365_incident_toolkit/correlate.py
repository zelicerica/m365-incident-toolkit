"""Deterministic correlations that retain links to source record identifiers."""

from collections import defaultdict
from collections.abc import Iterable

from .models import Event, Finding


def _event_ref(event: Event) -> str:
    return event.record_id or f"{event.source}:{event.timestamp.isoformat()}"


def correlate(events: Iterable[Event]) -> list[Finding]:
    ordered = sorted(events, key=lambda event: event.timestamp)
    sessions: dict[str, list[Event]] = defaultdict(list)
    tokens: dict[str, list[Event]] = defaultdict(list)
    findings: list[Finding] = []

    for event in ordered:
        if event.session_id:
            sessions[event.session_id].append(event)
        if event.token_id:
            tokens[event.token_id].append(event)

    for session_id, members in sessions.items():
        ips = {event.ip_address for event in members if event.ip_address}
        devices = {event.device_id for event in members if event.device_id}
        users = {event.user_id.casefold() for event in members if event.user_id}
        if len(users) > 1:
            findings.append(Finding(
                rule_id="SESSION_MULTIPLE_USERS",
                title="Session identifier associated with multiple users",
                severity="high",
                event_ids=tuple(_event_ref(event) for event in members),
                explanation=f"Session {session_id} is associated with {len(users)} users.",
            ))
        if len(ips) > 1 and len(devices) > 1:
            findings.append(Finding(
                rule_id="SESSION_IP_DEVICE_CHANGE",
                title="Session changed both IP address and device",
                severity="medium",
                event_ids=tuple(_event_ref(event) for event in members),
                explanation=(f"Session {session_id} spans {len(ips)} IP addresses and "
                             f"{len(devices)} device identifiers."),
            ))

    for token_id, members in tokens.items():
        users = {event.user_id.casefold() for event in members if event.user_id}
        devices = {event.device_id for event in members if event.device_id}
        if len(users) > 1 or len(devices) > 1:
            findings.append(Finding(
                rule_id="TOKEN_IDENTITY_CONTEXT_CHANGE",
                title="Token identifier crossed identity or device context",
                severity="high",
                event_ids=tuple(_event_ref(event) for event in members),
                explanation=(f"Token {token_id} spans {len(users)} users and "
                             f"{len(devices)} devices."),
            ))

    return findings

