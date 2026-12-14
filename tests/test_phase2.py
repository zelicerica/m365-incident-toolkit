import json

from m365_incident_toolkit.case import build_case
from m365_incident_toolkit.evidence import sha256_file
from m365_incident_toolkit.normalize import normalize_record


def test_directory_audit_preserves_actor_targets_and_changes() -> None:
    record = {
        "id": "audit-1", "activityDateTime": "2026-09-11T00:00:00Z",
        "activityDisplayName": "Add member to role", "correlationId": "corr-1",
        "result": "success", "loggedByService": "Core Directory",
        "initiatedBy": {"user": {"id": "user-1", "userPrincipalName": "admin@example.com",
                                 "ipAddress": "192.0.2.20"}},
        "targetResources": [{"id": "role-1", "displayName": "Global Reader",
                             "modifiedProperties": [{"displayName": "Role.DisplayName",
                                                     "oldValue": None,
                                                     "newValue": "Global Reader"}]}],
    }
    event = normalize_record(record, "entra_audit")
    assert event.user_id == "admin@example.com"
    assert event.actor_type == "user"
    assert event.target_ids == ("role-1",)
    assert event.modified_properties[0]["new_value"] == "Global Reader"


def test_build_case_preserves_bytes_and_writes_timelines(tmp_path) -> None:
    original = tmp_path / "audit.json"
    original.write_text(json.dumps([{
        "id": "audit-1", "activityDateTime": "2026-09-11T00:00:00Z",
        "activityDisplayName": "Update user", "result": "success",
        "initiatedBy": {"app": {"id": "app-1", "displayName": "Provisioner"}},
        "targetResources": [{"id": "user-1", "displayName": "Example User",
                             "modifiedProperties": []}],
    }]), encoding="utf-8")
    manifest = build_case("CASE-001", "Analyst", [("entra_audit", original)], tmp_path / "out")
    case_dir = tmp_path / "out" / "CASE-001"
    preserved = case_dir / manifest.artifacts[0].preserved_path
    assert preserved.read_bytes() == original.read_bytes()
    assert sha256_file(preserved) == manifest.artifacts[0].sha256
    assert (case_dir / "manifest.json").is_file()
    assert (case_dir / "reports" / "timeline.json").is_file()
    assert (case_dir / "reports" / "timeline.csv").is_file()
    assert (case_dir / "reports" / "timeline.html").is_file()
    assert (case_dir / "reports" / "findings.json").is_file()
