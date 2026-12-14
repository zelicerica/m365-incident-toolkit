"""Build a self-contained investigation case from exported evidence."""

import json
from dataclasses import asdict
from pathlib import Path

from . import __version__
from .correlate import correlate
from .evidence import EvidenceManifest, preserve_evidence
from .models import Event
from .normalize import normalize_record
from .timeline import write_timeline


def read_records(path: Path) -> list[dict]:
    text = path.read_text(encoding="utf-8-sig")
    if text.lstrip().startswith("["):
        records = json.loads(text)
    else:
        records = [json.loads(line) for line in text.splitlines() if line.strip()]
    if not isinstance(records, list) or not all(isinstance(item, dict) for item in records):
        raise ValueError(f"Evidence must contain JSON objects: {path}")
    return records


def build_case(
    case_id: str, analyst: str, inputs: list[tuple[str, Path]], output_dir: Path
) -> EvidenceManifest:
    case_dir = output_dir / _safe_case_id(case_id)
    case_dir.mkdir(parents=True, exist_ok=True)
    manifest = preserve_evidence(inputs, case_dir, case_id, analyst, __version__)
    events: list[Event] = []
    for artifact in manifest.artifacts:
        path = case_dir / artifact.preserved_path
        events.extend(normalize_record(record, artifact.source) for record in read_records(path))
    reports_dir = case_dir / "reports"
    write_timeline(events, reports_dir)
    findings = [asdict(finding) for finding in correlate(events)]
    (reports_dir / "findings.json").write_text(
        json.dumps(findings, indent=2, ensure_ascii=False) + "\n", encoding="utf-8"
    )
    return manifest


def _safe_case_id(case_id: str) -> str:
    safe = "".join(character for character in case_id if character.isalnum() or character in "-_")
    if not safe or safe != case_id:
        raise ValueError("Case ID may contain only letters, numbers, hyphens, and underscores")
    return safe

