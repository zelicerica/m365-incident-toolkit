# Architecture

The toolkit separates evidence acquisition from investigation logic:

1. Read-only collectors retrieve bounded Microsoft 365 records.
2. Raw responses are retained unchanged and hashed with SHA-256.
3. Normalizers map source-specific fields into a canonical `Event`.
4. Deterministic rules produce findings that reference source record IDs.
5. Reports distinguish observed facts from analytical conclusions.

## Case package

Phase 2 creates one directory per case containing a manifest, byte-for-byte evidence copies,
and derived reports. The manifest records the case ID, analyst, UTC creation time, tool version,
source type, original filename, preserved path, size, and SHA-256 digest. Derived timelines never
replace or rewrite the preserved source files.

The timeline and findings are deliberately separate: the timeline represents normalized observed
records, while findings contain deterministic analytical leads that require validation.

## Trust boundaries

Collectors will use application authentication through a secured backend. The analyst-facing
client does not receive broad Microsoft Graph or Exchange credentials. Future live endpoints
must enforce authentication, approved-group membership, business justification, bounded time
ranges, read-only operations, and immutable request logging.

## Cloud profiles

Microsoft authority, Graph, and Exchange endpoints are selected through explicit profiles.
Commercial is the first supported deployment. GCC and GCCH profiles exist to prevent endpoint
assumptions from leaking into collection code; they are not claims of feature parity.
