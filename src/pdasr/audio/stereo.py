from __future__ import annotations

from pathlib import Path
import json
import numpy as np
import soundfile as sf
from scipy.signal import correlate


def _channel_stats(x: np.ndarray) -> dict:
    x = np.asarray(x, dtype=np.float64)
    if x.size == 0:
        return {"rms": 0.0, "peak": 0.0, "clipping_ratio": 0.0, "near_silence_ratio": 1.0}
    return {
        "rms": float(np.sqrt(np.mean(x*x))),
        "peak": float(np.max(np.abs(x))),
        "clipping_ratio": float(np.mean(np.abs(x) >= 0.999)),
        "near_silence_ratio": float(np.mean(np.abs(x) <= 1e-5)),
    }


def inspect_stereo(path: str | Path, max_lag_ms: float = 5.0) -> dict:
    audio, sr = sf.read(str(path), dtype="float32", always_2d=True)
    channels = [_channel_stats(audio[:, i]) for i in range(audio.shape[1])]
    result = {"path": str(path), "sample_rate_hz": int(sr), "channels": int(audio.shape[1]),
              "duration_seconds": len(audio)/sr, "channel_stats": channels, "pairwise": []}
    if audio.shape[1] >= 2:
        a, b = audio[:, 0].astype(np.float64), audio[:, 1].astype(np.float64)
        if len(a) > 1_000_000:
            step = max(1, len(a)//1_000_000)
            a, b = a[::step], b[::step]
        corr = float(np.corrcoef(a, b)[0, 1]) if np.std(a) and np.std(b) else 0.0
        max_lag = max(1, int(sr * max_lag_ms / 1000))
        c = correlate(a, b, mode="full", method="fft")
        mid = len(c)//2
        window = c[mid-max_lag:mid+max_lag+1]
        lag = int(np.argmax(np.abs(window)) - max_lag)
        result["pairwise"].append({"channels": [0, 1], "pearson_correlation": corr,
                                   "estimated_lag_samples": lag,
                                   "estimated_lag_ms": lag*1000/sr,
                                   "possible_polarity_inversion": corr < -0.8})
    return result


def choose_channel(report: dict, override: int | None = None) -> int:
    n = report["channels"]
    if override is not None:
        if not 0 <= override < n:
            raise ValueError(f"channel override must be in [0, {n-1}]")
        return override
    if n == 1:
        return 0
    stats = report["channel_stats"]
    # Automatic selection is intentionally conservative: only reject an obviously
    # unusable channel. Loudness alone is not evidence of better speech quality.
    unusable = [
        i for i, item in enumerate(stats)
        if item["near_silence_ratio"] > 0.995 or item["clipping_ratio"] > 0.05
    ]
    if len(unusable) == 1:
        return 1 - unusable[0] if n == 2 else next(i for i in range(n) if i not in unusable)
    # If the channels are nearly identical and in phase, either channel is acceptable.
    pair = (report.get("pairwise") or [{}])[0]
    if pair.get("pearson_correlation", 0) > 0.98 and abs(pair.get("estimated_lag_ms", 999)) < 0.1:
        return 0
    # Ambiguous cases require listening/manual review; channel 0 is a provisional default.
    return 0


def prepare_audio_file(source: str | Path, destination: str | Path, target_sr: int = 16000,
                       channel: int | None = None, allow_trim: bool = False) -> dict:
    from scipy.signal import resample_poly
    source, destination = Path(source), Path(destination)
    report = inspect_stereo(source)
    selected = choose_channel(report, channel)
    pair = (report.get("pairwise") or [{}])[0]
    stats = report["channel_stats"]
    obvious_bad = [i for i, item in enumerate(stats)
                   if item["near_silence_ratio"] > 0.995 or item["clipping_ratio"] > 0.05]
    if channel is not None:
        decision_status = "manual_override"
    elif len(obvious_bad) == 1:
        decision_status = "automatic_obvious_bad_channel"
    elif report["channels"] == 1 or (pair.get("pearson_correlation", 0) > 0.98 and abs(pair.get("estimated_lag_ms", 999)) < 0.1):
        decision_status = "automatic_near_identical_channels"
    else:
        decision_status = "provisional_channel_0_requires_manual_review"
    audio, sr = sf.read(str(source), dtype="float32", always_2d=True)
    mono = audio[:, selected]
    if allow_trim:
        # Conservative outer trim only; never remove internal pauses.
        active = np.flatnonzero(np.abs(mono) > 1e-5)
        if active.size:
            pad = int(0.15 * sr)
            mono = mono[max(0, active[0]-pad):min(len(mono), active[-1]+pad+1)]
    if sr != target_sr:
        import math
        g = math.gcd(sr, target_sr)
        mono = resample_poly(mono, target_sr//g, sr//g).astype(np.float32)
    destination.parent.mkdir(parents=True, exist_ok=True)
    sf.write(str(destination), mono, target_sr, subtype="PCM_16")
    audit = {"source": source.name, "output": destination.name, "selected_channel": selected,
             "channel_decision_status": decision_status,
             "source_sample_rate_hz": sr, "target_sample_rate_hz": target_sr,
             "trim_outer_silence": allow_trim, "stereo_qc": report}
    return audit


def prepare_tree(input_root: str | Path, output_root: str | Path, target_sr: int = 16000,
                 channel: int | None = None, allow_trim: bool = False) -> int:
    src, dst = Path(input_root), Path(output_root)
    records = []
    for wav in sorted(src.rglob("*.wav")):
        rel = wav.relative_to(src)
        out = dst / rel
        records.append(prepare_audio_file(wav, out, target_sr, channel, allow_trim))
    dst.mkdir(parents=True, exist_ok=True)
    with (dst / "preprocessing_audit.jsonl").open("w", encoding="utf-8") as f:
        for record in records:
            f.write(json.dumps(record, ensure_ascii=False) + "\n")
    return len(records)
