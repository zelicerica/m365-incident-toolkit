# M365 Incident Investigation Toolkit

An evidence-preserving toolkit for correlating Microsoft Entra and Microsoft 365 audit records.

> **Status:** Phase 2 operates on exported evidence. It does not authenticate to a tenant or
> change tenant configuration.

## Capabilities

- Preserves source evidence byte-for-byte in a case package.
- Records SHA-256, size, original name, source, case ID, analyst, UTC creation time, and tool version.
- Normalizes common Entra sign-in and Unified Audit Log fields.
- Parses nested Entra directory audit actors, targets, correlation IDs, and modified properties.
- Correlates session IDs, token identifiers, devices, users, and IP addresses.
- Produces chronological JSON, CSV, and standalone HTML timelines.
- Stores observed timeline events separately from analytical findings.
- Keeps commercial, GCC, and GCCH endpoints in explicit profiles.

A finding is an investigative lead, not proof of compromise. Validate it against the preserved
raw evidence and the behavior of the originating Microsoft service.

## Quick start

Requires Python 3.11 or later.

```bash
python -m venv .venv
. .venv/bin/activate
python -m pip install -e ".[dev]"
pytest
```

Create a case from one or more JSON-array or JSON-Lines exports:

```bash
m365ir build-case \
  --case-id CASE-2026-001 \
  --analyst "Erica Zelickowski" \
  --output reports \
  --input entra_signin=exports/signins.json \
  --input entra_audit=exports/directory-audits.json \
  --input ual=exports/ual.jsonl
```

The resulting package contains:

```text
reports/CASE-2026-001/
  manifest.json
  evidence/
  reports/findings.json
  reports/timeline.csv
  reports/timeline.html
  reports/timeline.json
```

For a quick correlation of one export:

```bash
m365ir correlate exports/signins.json --source entra_signin
```

Do not commit production evidence, secrets, access tokens, tenant identifiers, or personal data.
The `evidence/` and `reports/` paths are ignored by Git.

## Roadmap

1. Expand source-specific normalization fixtures and detection rules.
2. Add bounded, read-only Entra sign-in and directory-audit collection.
3. Add Unified Audit Log and Exchange message-trace collectors.
4. Add Microsoft Graph activity, risk, and Defender sources.
5. Validate feature and endpoint differences for commercial, GCC, and GCCH.

See [architecture](docs/architecture.md) for trust boundaries and design constraints.

## License

MIT
