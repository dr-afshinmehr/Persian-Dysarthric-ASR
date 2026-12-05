from __future__ import annotations

import csv
import re
from pathlib import Path

from pdasr.data.manifest import read_manifest, validate_manifest_rows
from pdasr.schema import ManifestRecord

UA_RE = re.compile(r"^(?P<speaker>[^_]+)_(?P<block>B[123])_(?P<word>[^_]+)_(?P<mic>M[2-8])\.wav$", re.I)


def parse_uaspeech_filename(path: str | Path) -> dict[str, str]:
    name = Path(path).name
    match = UA_RE.match(name)
    if not match:
        raise ValueError(f"Unrecognised UA-Speech filename: {name}")
    data = {key: value for key, value in match.groupdict().items()}
    data["speaker"] = data["speaker"].upper()
    data["block"] = data["block"].upper()
    data["word"] = data["word"].upper()
    data["mic"] = data["mic"].upper()
    return data


def build_uaspeech_manifest(audio_root: str | Path, mlf_path: str | Path, speaker_id: str) -> list[dict[str, str]]:
    """Create rows from one speaker's MLF and corresponding local WAV files."""
    root = Path(audio_root).expanduser().resolve()
    mlf = Path(mlf_path)
    mapping = {}
    lines = mlf.read_text(encoding="utf-8", errors="replace").splitlines()
    for i, line in enumerate(lines):
        if line.startswith('"') and line.endswith('.lab"'):
            label = Path(line.strip('"').split("/")[-1]).stem
            if i + 1 < len(lines):
                mapping[label] = lines[i + 1].strip()
    rows = []
    for wav in sorted(root.rglob("*.wav")):
        try:
            parts = parse_uaspeech_filename(wav)
        except ValueError:
            continue
        if parts["speaker"] != speaker_id.upper():
            continue
        label = wav.stem
        transcript = mapping.get(label, "")
        if not transcript:
            continue
        group = f'{parts["speaker"]}_{parts["block"]}_{parts["word"]}'
        rows.append(ManifestRecord(
            dataset="ua_speech",
            utterance_id=label,
            speaker_id=parts["speaker"],
            audio_path=str(wav),
            prompt_id=parts["word"],
            split_group=group,
            task_type="isolated_word",
            task_categories="",
            transcript_reference=transcript,
            reference_text=transcript,
            reference_status="verified",
            block_id=parts["block"],
            word_id=parts["word"],
            microphone_id=parts["mic"],
            recording_group_id=group,
        ).to_dict())
    if not rows:
        raise FileNotFoundError(f"No matching UA-Speech WAV/MLF pairs found for {speaker_id}")
    return rows


def load_uaspeech_mapping(mapping_csv: str | Path) -> list[dict[str, str]]:
    rows = read_manifest(mapping_csv)
    for row in rows:
        if row.get("dataset") not in {"ua_speech", "uaspeech"}:
            raise ValueError("UA-Speech rows must use dataset='ua_speech'.")
        if not row.get("prompt_id") or not row.get("transcript_reference", row.get("reference_text")):
            raise ValueError("UA-Speech rows require prompt_id and transcript_reference.")
        if not row.get("block_id"):
            raise ValueError("UA-Speech rows require block_id (B1, B2 or B3).")
        if not row.get("recording_group_id"):
            row["recording_group_id"] = row.get("split_group") or row.get("utterance_id")
    errors = validate_manifest_rows(rows)
    if errors:
        raise ValueError("Invalid UA-Speech mapping: " + "; ".join(errors[:10]))
    return rows
