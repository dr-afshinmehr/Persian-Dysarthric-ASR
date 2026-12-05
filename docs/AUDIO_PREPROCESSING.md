# Audio quality control and conservative preprocessing

## Principles

Dysarthric speech may naturally contain prolonged transitions, pauses, repetitions, atypical phonation, reduced intensity, irregular rhythm and articulatory distortions. These are part of the target signal, not automatically defects. The pipeline must not “clean away” the speech characteristics being modelled.

1. Keep source audio immutable.
2. Scan headers and decode integrity before preprocessing.
3. Inspect stereo channels independently.
4. Produce derivatives with an audit record.
5. Never overwrite the source.
6. Start with channel selection and resampling; leave denoising and silence trimming disabled unless a controlled experiment justifies them.

## Stereo diagnostics

For each channel, compute duration, RMS, peak, clipping ratio and near-silence ratio. Across two channels, compute Pearson correlation and a lag estimate. Strong negative correlation may indicate polarity/phase inversion. Correlation is a diagnostic, not proof of identical microphones or a reason to average automatically.

Default channel policy:
- If channels are nearly identical and positively correlated, select the higher-quality channel (or test a documented mono mix as a separate condition).
- If one channel is clearly unusable, select the other and log the reason.
- If channels are negatively correlated or substantially different, do not average. Select one channel only after review.
- If quality is ambiguous, channel 0 is only a provisional choice and the audit log marks it `provisional_channel_0_requires_manual_review`. Listen to both channels and rerun with `--channel 0` or `--channel 1` after review. Loudness alone is never treated as proof of better speech quality.

## Safe default preparation

- Decode to float samples.
- Select one channel using the QC decision (manual override supported).
- Resample to 16 kHz for the initial HuBERT recipe.
- Do not apply aggressive denoising, dynamic compression, pitch shifting, time stretching or voice conversion by default.
- Do not trim internal pauses. Optional leading/trailing silence trimming is disabled by default and must be evaluated as a separate preprocessing condition.
- Store a JSONL audit record for each output.

## Quality flags are not automatic exclusions

Clipping, low RMS, long silence, non-standard duration or noisy environments should trigger review, not automatic deletion. Dysarthric speech may legitimately be quiet, slow or irregular. Exclude a file only for demonstrable technical corruption or a documented protocol reason; record exclusions and keep a missing-data ledger.

## Augmentation

Start with mild, reproducible augmentation applied only to training data: low-level additive noise, small gain changes and modest room/noise perturbations. Keep validation and test untouched. Avoid speed perturbation or time stretching in the first baseline because timing/rate may be clinically and linguistically meaningful in dysarthric speech. Any augmentation must be bounded, seeded and documented.
