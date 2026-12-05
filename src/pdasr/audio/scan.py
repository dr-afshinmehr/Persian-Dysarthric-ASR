"""WAV inventory scanner. Public reports include speaker codes and filenames by project policy;
absolute paths are never written to default reports."""
from __future__ import annotations

import argparse
import csv
import hashlib
import json
import math
import re
from collections import Counter
from pathlib import Path

import numpy as np
import soundfile as sf

UA_RE = re.compile(r"^(?P<speaker>[^_]+)_(?P<block>B[123])_(?P<word>[^_]+)_(?P<mic>M[2-8])\.wav$", re.I)


def _speaker_folder(path: Path, root: Path, dataset: str) -> str:
    rel = path.relative_to(root)
    if len(rel.parts) > 1:
        return rel.parts[0]
    if dataset.lower().startswith("pdsds") and root.name:
        return root.name
    if dataset.lower().startswith("ua"):
        m = UA_RE.match(path.name)
        if m:
            return m.group("speaker").upper()
    return "speaker_unknown"


def _scan_one(path: Path, root: Path, dataset: str, speaker_label: str, decode: bool) -> tuple[dict, list[str]]:
    row = {"dataset": dataset, "speaker_id_anon": speaker_label,
           "file_id": "file_id_" + path.name, "file_name": path.name,
           "extension": path.suffix.lower(), "file_size_bytes": path.stat().st_size,
           "sample_rate_hz": None, "channels": None, "frames": None, "duration_seconds": None,
           "format": None, "subtype": None, "bit_depth": None,
           "nominal_uncompressed_data_rate_bps": None, "peak_abs": None, "rms": None,
           "near_silence_ratio": None, "leading_silence_seconds": None,
           "trailing_silence_seconds": None, "decoded_frames": 0, "decode_ok": False,
           "card_id": "", "take_id": "", "task_type": "", "task_categories": "",
           "transcript_reference": ""}
    issues = []
    ua = UA_RE.match(path.name)
    if ua:
        row.update({"block_id": ua.group("block").upper(), "word_id": ua.group("word").upper(),
                    "microphone_id": ua.group("mic").upper(),
                    "recording_group_id": f'{speaker_label}_{ua.group("block").upper()}_{ua.group("word").upper()}'})
    else:
        row.update({"block_id": "", "word_id": "", "microphone_id": "", "recording_group_id": ""})
    try:
        info = sf.info(str(path))
        row.update({"sample_rate_hz": int(info.samplerate), "channels": int(info.channels),
                    "frames": int(info.frames), "duration_seconds": float(info.duration),
                    "format": str(info.format), "subtype": str(info.subtype)})
        row["bit_depth"] = {"PCM_8": 8, "PCM_16": 16, "PCM_24": 24, "PCM_32": 32,
                            "FLOAT": 32, "DOUBLE": 64}.get(str(info.subtype).upper())
        if row["bit_depth"]:
            row["nominal_uncompressed_data_rate_bps"] = row["sample_rate_hz"] * row["channels"] * row["bit_depth"]
    except Exception as exc:
        issues.append("HEADER_READ_ERROR")
        row["error_class"] = type(exc).__name__
        return row, issues
    if row["frames"] == 0:
        issues.append("EMPTY_AUDIO")
    if decode:
        try:
            count = 0; squares = 0.0; peak = 0.0; near = 0
            first = None; last = None; offset = 0
            with sf.SoundFile(str(path)) as f:
                while True:
                    block = f.read(65536, dtype="float32", always_2d=True)
                    if not block.size:
                        break
                    finite = np.isfinite(block)
                    if not finite.all():
                        issues.append("NON_FINITE_SAMPLES")
                        block = np.nan_to_num(block)
                    ab = np.abs(block)
                    peak = max(peak, float(ab.max(initial=0)))
                    squares += float(np.square(block, dtype=np.float64).sum())
                    near += int((ab <= 1e-5).sum()); count += block.size
                    active = np.flatnonzero(ab.max(axis=1) > 1e-5)
                    if active.size:
                        if first is None: first = offset + int(active[0])
                        last = offset + int(active[-1])
                    offset += len(block)
            row.update({"decoded_frames": offset, "decode_ok": True, "peak_abs": peak,
                        "rms": math.sqrt(squares/count) if count else 0.0,
                        "near_silence_ratio": near/count if count else 1.0})
            if first is None:
                row["leading_silence_seconds"] = row["duration_seconds"]
                row["trailing_silence_seconds"] = row["duration_seconds"]
                issues.append("ALL_NEAR_SILENCE")
            else:
                row["leading_silence_seconds"] = first / row["sample_rate_hz"]
                row["trailing_silence_seconds"] = max(0, offset-1-last) / row["sample_rate_hz"]
            if peak >= 0.999: issues.append("POSSIBLE_CLIPPING")
            if row["rms"] < 1e-5: issues.append("VERY_LOW_RMS")
            if offset != row["frames"]: issues.append("FRAME_COUNT_MISMATCH")
        except Exception as exc:
            row["error_class"] = type(exc).__name__
            issues.append("DECODE_ERROR")
    return row, sorted(set(issues))


def scan_audio(root: str | Path, dataset: str, output_dir: str | Path, decode_check: bool = True,
               speaker_prefix: str = "speaker", write_private_path_map: bool = False,
               manifest_csv: str | Path | None = None) -> dict:
    root, out = Path(root).expanduser().resolve(), Path(output_dir).expanduser().resolve()
    if not root.is_dir():
        raise NotADirectoryError(root)
    files = sorted(p for p in root.rglob("*") if p.is_file() and p.suffix.lower() == ".wav")
    if out == root or root in out.parents:
        files = [p for p in files if out not in p.parents]
    if not files:
        raise FileNotFoundError(f"No WAV files under {root}")
    folders = sorted({_speaker_folder(p, root, dataset) for p in files})
    speaker_map = {folder: f"{speaker_prefix}_{i:03d}_{folder}" for i, folder in enumerate(folders, 1)}
    manifest_by_name = {}
    if manifest_csv:
        import csv
        with Path(manifest_csv).open("r", encoding="utf-8-sig", newline="") as handle:
            for item in csv.DictReader(handle):
                key = Path(item.get("audio_path", "")).name
                if key:
                    manifest_by_name[key] = item
    inventory, issue_rows, private = [], [], []
    for p in files:
        speaker = speaker_map[_speaker_folder(p, root, dataset)]
        row, issues = _scan_one(p, root, dataset, speaker, decode_check)
        metadata = manifest_by_name.get(p.name, {})
        if metadata:
            row["speaker_id_anon"] = metadata.get("speaker_id") or speaker
            row["card_id"] = metadata.get("card_id", "")
            row["take_id"] = metadata.get("take_id", "")
            row["task_type"] = metadata.get("task_type", "")
            row["task_categories"] = metadata.get("task_categories", "")
            row["transcript_reference"] = metadata.get("transcript_reference") or metadata.get("reference_text", "")
        inventory.append(row)
        private.append({"file_id": row["file_id"], "speaker_id_anon": speaker, "source_path": str(p)})
        if issues:
            issue_rows.append({"dataset": dataset, "speaker_id_anon": speaker,
                               "file_id": row["file_id"], "file_name": p.name, "issue_codes": ";".join(issues)})
    out.mkdir(parents=True, exist_ok=True)
    def write_csv(name, rows, fieldnames=None):
        columns = fieldnames or (list(rows[0]) if rows else [])
        with (out/name).open("w", encoding="utf-8-sig", newline="") as f:
            w = csv.DictWriter(f, fieldnames=columns)
            w.writeheader()
            if rows:
                w.writerows(rows)
    write_csv("audio_inventory.csv", inventory)
    write_csv("audio_issues.csv", issue_rows,
              ["dataset", "speaker_id_anon", "file_id", "file_name", "issue_codes"])
    if write_private_path_map:
        write_csv("PRIVATE_do_not_share_path_map.csv", private)
    summary = {"dataset": dataset, "root_label": root.name, "total_wav_files": len(files),
               "speaker_count": len(folders), "speakers": sorted(set(r["speaker_id_anon"] for r in inventory)),
               "issue_file_count": len(issue_rows),
               "issue_code_counts": dict(Counter(code for r in issue_rows for code in r["issue_codes"].split(";") if code)),
               "sample_rate_distribution": dict(Counter(str(r["sample_rate_hz"]) for r in inventory)),
               "channel_distribution": dict(Counter(str(r["channels"]) for r in inventory)),
               "duration_seconds": {"min": min(r["duration_seconds"] for r in inventory if r["duration_seconds"] is not None),
                                     "max": max(r["duration_seconds"] for r in inventory if r["duration_seconds"] is not None)}}
    (out/"audio_scan_summary.json").write_text(json.dumps(summary, ensure_ascii=False, indent=2), encoding="utf-8")
    return summary


def main():
    p = argparse.ArgumentParser(description="Recursively scan WAV audio headers and integrity.")
    p.add_argument("--root", required=True); p.add_argument("--dataset", required=True)
    p.add_argument("--output-dir", required=True); p.add_argument("--speaker-prefix", default="speaker")
    p.add_argument("--manifest", help="Optional local manifest CSV to enrich PDSDS card/take/task metadata.")
    p.add_argument("--decode-check", action="store_true"); p.add_argument("--write-private-path-map", action="store_true")
    a = p.parse_args()
    print(json.dumps(scan_audio(a.root, a.dataset, a.output_dir, a.decode_check, a.speaker_prefix,
                                a.write_private_path_map, a.manifest), ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
