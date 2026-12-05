from __future__ import annotations
import random
import numpy as np


def augment_waveform(waveform, probability=0.25, gain_db=(-2.0, 2.0), noise_snr_db=(25.0, 40.0), seed=None):
    """Mild training-only gain/noise augmentation; no time/pitch modification."""
    rng = random.Random(seed)
    x = np.asarray(waveform, dtype=np.float32).copy()
    if rng.random() > probability:
        return x
    gain = 10 ** (rng.uniform(*gain_db) / 20)
    x *= gain
    if rng.random() < 0.5:
        rms = float(np.sqrt(np.mean(x*x) + 1e-12))
        snr = rng.uniform(*noise_snr_db)
        noise_rms = rms / (10 ** (snr / 20))
        noise = np.random.default_rng(rng.randrange(2**32)).normal(0, noise_rms, size=x.shape)
        x = x + noise.astype(np.float32)
    return np.clip(x, -1.0, 1.0)
