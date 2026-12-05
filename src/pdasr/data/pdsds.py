from __future__ import annotations

import csv
from pathlib import Path, PureWindowsPath
import re

from pdasr.schema import ManifestRecord


def _get_column(row: dict[str, str], starts_with: str) -> str:
    for key, value in row.items():
        if (key or "").replace("\u200c", "").strip().startswith(starts_with):
            return value or ""
    return ""


def _lines(value: str) -> list[str]:
    return [line.strip().strip('"') for line in (value or "").replace("\r", "").split("\n") if line.strip()]


def _relative_parts(raw_path: str) -> tuple[str, ...]:
    win = PureWindowsPath(raw_path.strip())
    parts = list(win.parts)
    if win.drive and parts and parts[0] == win.drive:
        parts = parts[1:]
    return tuple(part for part in parts if part not in {"\\\\", "/", ""})


def _resolve_local_path(audio_root: str | Path, raw_path: str, filename: str) -> str:
    root = Path(audio_root).expanduser()
    parts = _relative_parts(raw_path)
    if parts:
        # Strip any leading dataset root component if the CSV stores an absolute Windows path.
        while parts and parts[0].lower() in {"dysarthria_datasets", "pdsds"}:
            parts = parts[1:]
        return str(root.joinpath(*parts).resolve())
    return str((root / filename).resolve())


def _read_taxonomy(path: str | Path | None) -> dict[int, dict[str, str]]:
    if path is None:
        return {}
    result = {}
    with Path(path).open("r", encoding="utf-8-sig", newline="") as handle:
        for row in csv.DictReader(handle):
            try:
                card = int(row.get("card_id") or row.get("id") or "")
            except ValueError:
                continue
            result[card] = {
                "task_type": (row.get("task_type") or "").strip(),
                "task_categories": (row.get("task_categories") or row.get("categories") or "").strip(),
                "transcript_reference": (row.get("transcript_reference") or row.get("task") or "").strip(),
            }
    return result


def prepare_pdsds_manifest(
    sheet_path: str | Path,
    audio_root: str | Path,
    speaker_id: str,
    dataset_name: str = "pdsds",
    taxonomy_path: str | Path | None = None,
) -> list[dict[str, str]]:
    taxonomy = _read_taxonomy(taxonomy_path)
    rows_out: list[dict[str, str]] = []
    with Path(sheet_path).open("r", encoding="utf-8-sig", newline="") as handle:
        reader = csv.DictReader(handle)
        for line_number, row in enumerate(reader, start=2):
            raw_card = (row.get("شماره کارت") or row.get("شماره هر کارت") or row.get("card_id") or "").strip()
            try:
                card = int(raw_card)
            except ValueError as exc:
                raise ValueError(f"Invalid card number on CSV line {line_number}: {raw_card!r}") from exc
            prompt_text = (row.get("متن کارت") or _get_column(row, "محتوا")
                           or _get_column(row, "متن") or row.get("task") or "").strip()
            filenames = (_lines(_get_column(row, "مشخصات فایل"))
                         or _lines(_get_column(row, "نام فایل"))
                         or _lines(row.get("filenames", "")))
            paths = (_lines(_get_column(row, "آدرس فایل"))
                     or _lines(_get_column(row, "آدرس ذخیره"))
                     or _lines(row.get("paths", "")))
            if not paths and filenames:
                paths = filenames
            if len(filenames) != len(paths):
                raise ValueError(f"Card {card}: filenames and paths have different counts.")
            meta = taxonomy.get(card, {})
            task_type = meta.get("task_type") or ("counting" if card == 96 else "spontaneous" if card == 101 else "prompted_task")
            if card == 96:
                task_type = "counting"
            if card == 101:
                task_type = "spontaneous"
            category = meta.get("task_categories", "")
            transcript = meta.get("transcript_reference") or prompt_text
            for take_index, (filename, raw_path) in enumerate(zip(filenames, paths), start=1):
                take_id = Path(filename).stem
                if not take_id:
                    take_id = f"take_{take_index:04d}"
                is_spontaneous = task_type.lower() in {"spontaneous", "spontaneous speech"}
                is_counting = card == 96 or task_type.lower() == "counting"
                reference_status = ("manual_transcription_required" if (is_spontaneous or is_counting)
                                    else "from_prompt_pending_review")
                reference = "" if (is_spontaneous or is_counting) else transcript
                uid = f"{speaker_id}_card_{card:03d}_{take_id}"
                split_group = f"spontaneous_{take_id}" if is_spontaneous else f"card_{card:03d}"
                rows_out.append(ManifestRecord(
                    dataset=dataset_name,
                    utterance_id=uid,
                    speaker_id=speaker_id,
                    audio_path=_resolve_local_path(audio_root, raw_path, filename),
                    prompt_id=f"card_{card:03d}",
                    split_group=split_group,
                    task_type=task_type,
                    task_categories=category,
                    card_id=str(card),
                    take_id=take_id,
                    transcript_reference=reference,
                    reference_text=reference,
                    reference_status=reference_status,
                    source_sample_rate_hz="44100",
                ).to_dict())
    if not rows_out:
        raise ValueError("No recordings were found in the supplied PDSDS speaker sheet.")
    return rows_out
