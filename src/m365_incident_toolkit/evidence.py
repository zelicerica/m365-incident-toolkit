"""Evidence hashing helpers."""

import hashlib
import json
import shutil
from collections.abc import Mapping
from dataclasses import asdict, dataclass
from datetime import datetime, timezone
from pathlib import Path
from typing import Any


def canonical_json(record: Mapping[str, Any]) -> bytes:
    return json.dumps(
        record, sort_keys=True, separators=(",", ":"), ensure_ascii=False
    ).encode("utf-8")


def sha256_record(record: Mapping[str, Any]) -> str:
    return hashlib.sha256(canonical_json(record)).hexdigest()


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


@dataclass(frozen=True, slots=True)
class EvidenceArtifact:
    source: str
    original_name: str
    preserved_path: str
    sha256: str
    size_bytes: int


@dataclass(frozen=True, slots=True)
class EvidenceManifest:
    schema_version: str
    case_id: str
    analyst: str
    created_at_utc: str
    tool_version: str
    artifacts: tuple[EvidenceArtifact, ...]

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


def preserve_evidence(
    inputs: list[tuple[str, Path]], case_dir: Path, case_id: str, analyst: str,
    tool_version: str,
) -> EvidenceManifest:
    evidence_dir = case_dir / "evidence"
    evidence_dir.mkdir(parents=True, exist_ok=True)
    artifacts: list[EvidenceArtifact] = []
    for index, (source, original) in enumerate(inputs, start=1):
        if not original.is_file():
            raise FileNotFoundError(original)
        digest = sha256_file(original)
        safe_name = Path(original.name).name
        destination = evidence_dir / f"{index:03d}-{digest[:12]}-{safe_name}"
        if destination.exists():
            if sha256_file(destination) != digest:
                raise ValueError(f"Existing preserved evidence failed verification: {destination}")
        else:
            shutil.copyfile(original, destination)
        artifacts.append(EvidenceArtifact(
            source=source,
            original_name=safe_name,
            preserved_path=destination.relative_to(case_dir).as_posix(),
            sha256=digest,
            size_bytes=original.stat().st_size,
        ))
    manifest = EvidenceManifest(
        schema_version="1.0",
        case_id=case_id,
        analyst=analyst,
        created_at_utc=datetime.now(timezone.utc).isoformat(),
        tool_version=tool_version,
        artifacts=tuple(artifacts),
    )
    (case_dir / "manifest.json").write_text(
        json.dumps(manifest.to_dict(), indent=2, ensure_ascii=False) + "\n", encoding="utf-8"
    )
    return manifest


def verify_manifest(case_dir: Path, manifest: EvidenceManifest) -> list[str]:
    failures: list[str] = []
    for artifact in manifest.artifacts:
        path = case_dir / artifact.preserved_path
        if not path.is_file() or sha256_file(path) != artifact.sha256:
            failures.append(artifact.preserved_path)
    return failures

