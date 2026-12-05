from __future__ import annotations

import csv
from pathlib import Path
from typing import Iterable

from pdasr.schema import MANIFEST_FIELDS, REQUIRED_FIELDS


def read_manifest(path: str | Path) -> list[dict[str, str]]:
    with Path(path).open("r", encoding="utf-8-sig", newline="") as handle:
        reader = csv.DictReader(handle)
        missing = REQUIRED_FIELDS - set(reader.fieldnames or [])
        if missing:
            raise ValueError(f"Manifest is missing required columns: {', '.join(sorted(missing))}")
        rows = []
        for row in reader:
            item = {key: (value or "") for key, value in row.items()}
            if not item.get("transcript_reference") and item.get("reference_text"):
                item["transcript_reference"] = item["reference_text"]
            if not item.get("reference_text") and item.get("transcript_reference"):
                item["reference_text"] = item["transcript_reference"]
            rows.append(item)
        return rows


def write_manifest(rows: Iterable[dict[str, str]], path: str | Path) -> None:
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8-sig", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=MANIFEST_FIELDS, extrasaction="ignore")
        writer.writeheader()
        for row in rows:
            item = dict(row)
            if not item.get("transcript_reference") and item.get("reference_text"):
                item["transcript_reference"] = item["reference_text"]
            if not item.get("reference_text") and item.get("transcript_reference"):
                item["reference_text"] = item["transcript_reference"]
            writer.writerow({field: item.get(field, "") for field in MANIFEST_FIELDS})


def validate_manifest_rows(rows: list[dict[str, str]], check_audio: bool = False) -> list[str]:
    errors: list[str] = []
    seen: set[str] = set()
    for number, row in enumerate(rows, start=2):
        uid = (row.get("utterance_id") or "").strip()
        if not uid:
            errors.append(f"Row {number}: empty utterance_id")
        elif uid in seen:
            errors.append(f"Row {number}: duplicate utterance_id {uid}")
        seen.add(uid)
        for field in REQUIRED_FIELDS:
            if not (row.get(field) or "").strip():
                errors.append(f"Row {number}: empty {field}")
        status = (row.get("reference_status") or "").strip()
        reference = (row.get("transcript_reference") or row.get("reference_text") or "").strip()
        if status == "verified" and not reference:
            errors.append(f"Row {number}: verified reference is empty")
        if check_audio and not Path(row.get("audio_path") or "").is_file():
            errors.append(f"Row {number}: audio file not found")
    return errors
