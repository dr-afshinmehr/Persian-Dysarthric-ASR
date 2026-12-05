# Initial model: HuBERT-CTC

## Why this is a starting point

HuBERT provides self-supervised speech representations and can be fine-tuned with a CTC classification head for ASR. The baseline is modular and replaceable. Model selection remains an empirical research decision; the eventual dissertation architecture may include fine-tuning changes, alternative decoders, augmentation, or a new architecture.

## Training conditions

- One run per speaker and corpus.
- Train on the training split only.
- Use validation for checkpoint selection/early stopping.
- Evaluate test once after model selection.
- Keep the pretrained checkpoint and tokenizer vocabulary fixed and recorded per experiment.
- Start with conservative augmentation, only on training batches.

## Vocabulary

CTC needs a character vocabulary aligned to the language and normalisation rules. Use a separately reviewed vocabulary for Persian and English. The included script builds a character vocabulary from verified training references only; do not build it from test references.

## Augmentation

The baseline provides a conservative waveform augmentation module (gain and optional low-level noise). Validation and test never receive augmentation. Do not apply time stretching, pitch shifting, aggressive denoising or generative voice transformations in the initial experiment.

## LLM boundary

The LLM module is an optional text-only post-processing experiment. It receives an ASR hypothesis, not audio. It must not receive patient identifiers or private metadata. Its output is a separate hypothesis and is never considered ground truth. Compare:
1. raw HuBERT-CTC hypothesis;
2. LLM-postprocessed hypothesis;
3. independently verified human reference.
