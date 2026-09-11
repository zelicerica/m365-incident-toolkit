"""Command-line entry point for offline evidence correlation."""

import argparse
import json
from dataclasses import asdict
from pathlib import Path

from .correlate import correlate
from .normalize import normalize_record


def main() -> None:
    parser = argparse.ArgumentParser(prog="m365ir")
    parser.add_argument("input", type=Path, help="JSON array or JSON Lines evidence file")
    parser.add_argument("--source", required=True, help="entra_signin, ual, or message_trace")
    args = parser.parse_args()

    text = args.input.read_text(encoding="utf-8")
    records = json.loads(text) if text.lstrip().startswith("[") else [
        json.loads(line) for line in text.splitlines() if line.strip()
    ]
    findings = correlate(normalize_record(record, args.source) for record in records)
    print(json.dumps([asdict(finding) for finding in findings], indent=2))


if __name__ == "__main__":
    main()

