# M365 Incident Investigation Toolkit

An evidence-preserving toolkit for correlating Microsoft Entra and Microsoft 365 audit records.

> **Status:** Early MVP. The current release operates on exported evidence and does not authenticate
> to a tenant or change tenant configuration.

## First working slice

The toolkit currently:

- normalizes common Entra sign-in and Unified Audit Log field names;
- retains each complete source record;
- creates stable SHA-256 hashes of canonical JSON records;
- correlates session IDs, unique token identifiers, device IDs, users, and IP addresses;
- emits deterministic findings that link back to source record IDs;
- keeps Microsoft commercial, GCC, and GCCH endpoints in explicit configuration profiles.

A finding is an investigative lead, not proof of compromise. Analysts must validate it against the
raw evidence and the behavior of the originating Microsoft service.

## Quick start

Requires Python 3.11 or later.

```bash
python -m venv .venv
. .venv/bin/activate
python -m pip install -e ".[dev]"
pytest
m365ir evidence.json --source entra_signin
```

The input may be a JSON array or JSON Lines file. Do not commit production evidence, secrets,
access tokens, tenant identifiers, or personal data. The `evidence/` and `reports/` paths are
ignored by Git.

## Roadmap

1. Expand source-specific normalization fixtures.
2. Add a versioned evidence manifest and chain-of-custody export.
3. Add bounded, read-only Entra sign-in collection.
4. Add Unified Audit Log and Exchange message-trace collectors.
5. Add investigation timelines and fact/conclusion-separated reports.
6. Add DLP, Defender for Cloud Apps, and Defender incident sources.
7. Validate feature and endpoint differences for commercial, GCC, and GCCH.

See [architecture](docs/architecture.md) for trust boundaries and design constraints.

## License

MIT
