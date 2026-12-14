"""Unified, deterministic timeline exports."""

import csv
import html
import json
from dataclasses import asdict
from pathlib import Path
from typing import Any

from .models import Event


FIELDS = (
    "timestamp", "source", "operation", "result", "user_id", "actor_type", "session_id",
    "token_id", "device_id", "ip_address", "application", "resource", "correlation_id",
    "record_id", "target_ids", "modified_properties",
)


def event_to_dict(event: Event) -> dict[str, Any]:
    value = asdict(event)
    value.pop("raw", None)
    value["timestamp"] = event.timestamp.isoformat().replace("+00:00", "Z")
    return value


def write_timeline(events: list[Event], output_dir: Path) -> None:
    output_dir.mkdir(parents=True, exist_ok=True)
    rows = [event_to_dict(event) for event in sorted(events, key=lambda item: item.timestamp)]
    (output_dir / "timeline.json").write_text(
        json.dumps(rows, indent=2, ensure_ascii=False) + "\n", encoding="utf-8"
    )
    with (output_dir / "timeline.csv").open("w", encoding="utf-8", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=FIELDS, extrasaction="ignore")
        writer.writeheader()
        for row in rows:
            csv_row = dict(row)
            csv_row["target_ids"] = json.dumps(row["target_ids"], ensure_ascii=False)
            csv_row["modified_properties"] = json.dumps(
                row["modified_properties"], ensure_ascii=False
            )
            writer.writerow(csv_row)
    _write_html(rows, output_dir / "timeline.html")


def _write_html(rows: list[dict[str, Any]], path: Path) -> None:
    table_rows = []
    for row in rows:
        cells = "".join(
            f"<td>{html.escape(_display(row.get(field)))}</td>" for field in FIELDS[:14]
        )
        table_rows.append(f"<tr>{cells}</tr>")
    headers = "".join(f"<th>{html.escape(field)}</th>" for field in FIELDS[:14])
    document = f"""<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width">
<title>M365 investigation timeline</title><style>
body{{font:14px system-ui;margin:2rem;color:#17202a}} table{{border-collapse:collapse;width:100%}}
th,td{{border:1px solid #ccd1d1;padding:.45rem;text-align:left;vertical-align:top}}
th{{background:#eaf2f8;position:sticky;top:0}} tr:nth-child(even){{background:#f8f9f9}}
</style></head><body><h1>M365 investigation timeline</h1>
<p>Observed normalized events. Interpretive findings are stored separately.</p>
<table><thead><tr>{headers}</tr></thead><tbody>{''.join(table_rows)}</tbody></table>
</body></html>"""
    path.write_text(document, encoding="utf-8")


def _display(value: Any) -> str:
    if value is None:
        return ""
    if isinstance(value, (list, tuple, dict)):
        return json.dumps(value, ensure_ascii=False)
    return str(value)

