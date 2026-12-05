# Persian Dysarthric Automatic Speech Recognition (PDASR)

**A reproducible, speaker-dependent research framework for dysarthric speech recognition across Persian PDSDS and the English UA-Speech corpus.**

![Python](https://img.shields.io/badge/Python-3.10%2B-blue)
![Status](https://img.shields.io/badge/status-research%20framework-orange)
![Model](https://img.shields.io/badge/initial%20backbone-HuBERT-purple)
![Privacy](https://img.shields.io/badge/patient%20audio-not%20distributed-success)
![Tests](https://github.com/OWNER/REPOSITORY/actions/workflows/tests.yml/badge.svg)

> **Research status:** HuBERT-CTC is the initial, replaceable baseline. No performance claim is made until experiments have been run on the locally authorised corpora. The final dissertation architecture may differ or be newly developed.

## Research objective

Build and evaluate a speaker-dependent ASR pipeline for dysarthric speech, using two distinct corpora:

- **PDSDS** — a private Persian dysarthric-speech collection associated with [pdsds.ir](https://pdsds.ir).
- **UA-Speech** — the Universal Access Speech Corpus, used under its own access and licence conditions.

Experiments are run separately on each corpus and reported with corpus-appropriate protocols. WER, CER and detailed error analyses are reported per speaker and task. Raw scores across Persian and English are not interpreted as a language-neutral head-to-head comparison.

## Core design decisions

| Area | Current design |
|---|---|
| Initial acoustic backbone | HuBERT + CTC head |
| Model paradigm | Speaker-dependent; a separate run/model per speaker |
| PDSDS split | 70% train / 15% validation / 15% test, grouped by card |
| PDSDS repeated takes | All takes of a prompted card stay in one partition |
| PDSDS spontaneous card 101 | Separate spontaneous-speech condition; each distinct take is a group, with human transcription required for WER/CER |
| PDSDS card 96 | Counting task, not spontaneous speech |
| PDSDS metadata | `card_id`, `take_id`, `task_type`, `task_categories`, `transcript_reference` |
| UA-Speech split | B1+B3 train pool, grouped validation carved from B1+B3, B2 test |
| UA microphone recordings | All microphones belonging to one production group remain together |
| Audio preparation | Inspect first; preserve originals; conservative, auditable preprocessing |
| LLM use | Optional hypothesis review/post-processing only; never silently replaces ground truth |
| Data governance | No patient audio, private manifests, raw paths, or patient-level information in GitHub |

## Quick start

```bash
# 1. Create an environment
python -m venv .venv
# Windows:
.venv\Scripts\activate
# macOS/Linux:
source .venv/bin/activate

# 2. Install the project
python -m pip install --upgrade pip
pip install -e ".[dev,asr]"

# 3. Run tests
pytest -q

# 4. Inspect local audio (outputs must stay outside Git-tracked data)
pdasr-scan-audio --root "D:/datasets/PDSDS/voices" --dataset pdsds \
  --output-dir "D:/pdasr-local/reports/pdsds-scan" --decode-check \
  --manifest "D:/pdasr-local/manifests/CP101.csv"

# 5. Inspect stereo channel quality and create conservative mono derivatives
pdasr prepare-audio --input-root "D:/datasets/PDSDS/voices/CP101" \
  --output-root "D:/pdasr-local/processed/CP101" --target-sr 16000

# 6. Build a PDSDS manifest from a speaker's CSV export
pdasr prepare-pdsds --sheet "D:/metadata/CP101.csv" \
  --audio-root "D:/datasets/PDSDS" --speaker-id "speaker_001_CP101" \
  --taxonomy "data/metadata/pdsds_card_taxonomy.csv" \
  --output "D:/pdasr-local/manifests/CP101.csv"

# 7. Create speaker-dependent PDSDS splits
pdasr make-splits --input "D:/pdasr-local/manifests/CP101.csv" \
  --output "D:/pdasr-local/manifests/CP101_split.csv" \
  --strategy pdsds_card_grouped --seed 42

# 8. Remap the manifest to the processed audio tree (keep the original manifest too)
pdasr-remap-manifest --input "D:/pdasr-local/manifests/CP101.csv" \\
  --source-root "D:/datasets/PDSDS/voices/CP101" \\
  --processed-root "D:/pdasr-local/processed/CP101" \\
  --output "D:/pdasr-local/manifests/CP101_processed.csv"

# 9. Build a character vocabulary from verified TRAIN references only
pdasr-build-vocab --manifest "D:/pdasr-local/manifests/CP101_split.csv" \
  --output "D:/pdasr-local/vocab/CP101.json" --language fa

# 10. Fine-tune one HuBERT-CTC model for this speaker
python scripts/train_hubert.py --manifest "D:/pdasr-local/manifests/CP101_split.csv" \
  --vocab "D:/pdasr-local/vocab/CP101.json" --speaker-id "speaker_001_CP101" \
  --output-dir "D:/pdasr-local/checkpoints/CP101"

# 11. Prepare UA-Speech from its MLF and create the fixed protocol
pdasr make-splits --input "D:/pdasr-local/manifests/M04.csv" \
  --output "D:/pdasr-local/manifests/M04_split.csv" \
  --strategy uaspeech_b1b3_b2 --seed 42

# 12. After training, run inference and score only verified references
python scripts/infer_hubert.py --model-dir "D:/pdasr-local/checkpoints/CP101" \
  --manifest "D:/pdasr-local/manifests/CP101_split.csv" --speaker-id "speaker_001_CP101" \
  --split test --output "D:/pdasr-local/predictions/CP101_test.csv"
pdasr evaluate --input "D:/pdasr-local/predictions/CP101_test.csv" \
  --output "D:/pdasr-local/results/CP101_scores.csv"
```

Commands above are templates: replace paths with local paths. Local audio, source CSVs, manifests and reports are intentionally excluded from Git.

## Repository map

```text
PDASR/
├── .github/workflows/       # CI tests
├── configs/                 # Public example configurations
├── data/templates/          # Empty schemas only; no corpus data
├── docs/                    # Protocol, privacy, preprocessing, model notes
├── scripts/                 # Training / utility entry points
├── src/pdasr/
│   ├── audio/               # Inventory, stereo QC, conservative preprocessing
│   ├── data/                # PDSDS and UA-Speech importers/manifests
│   ├── models/              # Replaceable HuBERT-CTC baseline
│   ├── metrics/             # WER/CER
│   ├── llm/                 # Optional text-only hypothesis review
│   └── splits.py            # Leakage-aware split logic
└── tests/                   # Unit tests with synthetic fixtures only
```

## Important scientific safeguards

1. **Speaker dependence:** each speaker's data are split and trained independently. Do not merge speaker identities into a speaker-independent claim.
2. **No microphone leakage:** all microphone files from one UA-Speech production (`speaker + block + word ID`) are assigned to one partition.
3. **No repeated-card leakage:** all PDSDS takes of a prompted card remain in one partition. Card 101 is handled as spontaneous speech and grouped by individual take.
4. **No destructive cleaning:** dysarthric timing, pauses, repetitions, articulatory distortions and atypical phonation are potentially meaningful. Automatic processing must not erase them.
5. **Ground truth integrity:** prompted text is a transcript candidate, not proof that the speaker produced it exactly. Human review is required where appropriate. Spontaneous speech needs human transcription.
6. **LLM separation:** keep acoustic-model hypotheses, LLM-edited hypotheses and human references in separate fields. Report raw ASR metrics separately from post-processed metrics.
7. **Privacy:** the public repository contains code, documentation, schemas and aggregate/non-identifying metadata templates only. Do not commit audio, source paths, speaker sheets, private manifests, credentials, or patient characteristics.

## Model strategy

HuBERT-CTC is the initial baseline because it provides a self-supervised acoustic representation that can be fine-tuned for ASR. The code is modular: future work may compare wav2vec 2.0, Whisper-derived systems, different CTC/decoder heads, augmentation policies, language-model rescoring, or a new architecture. The initial baseline is not a claim about the final model.

## Citation and corpus permissions

- UA-Speech: cite Kim et al., “Dysarthric Speech Database for Universal Access Research,” Interspeech 2008. Follow the corpus licence and access agreement. Do not redistribute its audio or derived material that violates the licence.
- PDSDS: cite/acknowledge the PDSDS project according to the research team's approved wording and ethics/governance requirements.

## Contributing

See [CONTRIBUTING.md](CONTRIBUTING.md), [DATA_GOVERNANCE.md](docs/DATA_GOVERNANCE.md), and [EXPERIMENTAL_PROTOCOL.md](docs/EXPERIMENTAL_PROTOCOL.md).

## Disclaimer

This repository is a research tool, not a clinical diagnostic or treatment device. Model outputs must not be used as a substitute for professional assessment.
