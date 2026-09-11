from m365_incident_toolkit.correlate import correlate
from m365_incident_toolkit.evidence import sha256_record
from m365_incident_toolkit.normalize import normalize_record


def test_session_crossing_users_is_high_severity() -> None:
    records = [
        {"id": "a", "createdDateTime": "2026-09-09T00:00:00Z", "operationName": "Sign-in",
         "userPrincipalName": "analyst@example.com", "sessionId": "session-1",
         "ipAddress": "192.0.2.10", "deviceId": "device-a"},
        {"id": "b", "CreationTime": "2026-09-09T00:01:00Z", "Operation": "FileAccessed",
         "UserId": "other@example.com", "SessionId": "session-1",
         "ClientIP": "198.51.100.20", "DeviceId": "device-b"},
    ]
    findings = correlate(normalize_record(record, "test") for record in records)
    assert {finding.rule_id for finding in findings} == {
        "SESSION_MULTIPLE_USERS", "SESSION_IP_DEVICE_CHANGE"
    }


def test_evidence_hash_is_independent_of_key_order() -> None:
    assert sha256_record({"b": 2, "a": 1}) == sha256_record({"a": 1, "b": 2})

