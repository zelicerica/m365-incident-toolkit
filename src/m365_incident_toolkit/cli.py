"""Command-line entry point for offline evidence correlation."""

import argparse
import json
from dataclasses import asdict
from pathlib import Path

from .case import build_case, read_records
from .correlate import correlate
from .normalize import normalize_record


def main() -> None:
    parser = argparse.ArgumentParser(prog="m365ir")
    commands = parser.add_subparsers(dest="command", required=True)
    correlate_parser = commands.add_parser("correlate", help="Correlate a single export")
    correlate_parser.add_argument("input", type=Path)
    correlate_parser.add_argument("--source", required=True)
    case_parser = commands.add_parser("build-case", help="Create a preserved case package")
    case_parser.add_argument("--case-id", required=True)
    case_parser.add_argument("--analyst", required=True)
    case_parser.add_argument("--output", type=Path, default=Path("reports"))
    case_parser.add_argument(
        "--input", action="append", required=True, metavar="SOURCE=PATH",
        help="Repeat for each evidence export, for example entra_audit=audit.json",
    )
    args = parser.parse_args()
    if args.command == "correlate":
        findings = correlate(
            normalize_record(record, args.source) for record in read_records(args.input)
        )
        print(json.dumps([asdict(finding) for finding in findings], indent=2))
        return
    inputs = [_parse_input(value) for value in args.input]
    manifest = build_case(args.case_id, args.analyst, inputs, args.output)
    print(json.dumps(manifest.to_dict(), indent=2))


def _parse_input(value: str) -> tuple[str, Path]:
    source, separator, path = value.partition("=")
    if not separator or not source or not path:
        raise ValueError(f"Invalid --input {value!r}; expected SOURCE=PATH")
    return source, Path(path)


if __name__ == "__main__":
    main()
