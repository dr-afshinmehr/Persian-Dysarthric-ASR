# Data governance and privacy

## Public repository contents

Permitted public content:
- Source code, tests, documentation and configuration examples.
- Empty CSV schemas and synthetic fixtures.
- Dataset descriptions at an aggregate level that have been approved for public release.
- Public corpus citations and licence summaries.

Never commit:
- PDSDS or UA-Speech audio.
- Per-speaker CSV exports, manifests containing real local paths, private path maps, or per-participant records.
- Patient names, contact details, diagnoses, clinical notes, demographics, consent records or other participant-level attributes.
- API keys, access links, private credentials, or restricted corpus documentation.

PDSDS participant codes such as `CP101` may be used in a local research workspace according to the project owner's stated governance permission. Public releases should still prefer synthetic examples and should not disclose any participant-level characteristics. The project owner is responsible for checking the applicable ethics approval and data-use terms before publishing metadata.

## Local/remote separation

Use a private local root such as `D:/pdasr-local/`. Keep audio and generated manifests outside the Git repository. `.gitignore` excludes common local-data and model-output folders, but this is a safety net, not a substitute for checking `git status` before every push.

Recommended pre-push check:

```bash
git status --short
git ls-files | findstr /i ".wav .flac .mp3 .csv .json"
```

Review every staged file. A CSV can contain sensitive paths or participant metadata even when it contains no audio.

## Raw data and derivatives

Keep the original audio read-only. Preprocessed derivatives must be reproducible from source recordings and configuration. Store a local processing log containing input file hash, channel decision, target sample rate, operation list, output hash and software version. Do not put the local log or file hashes in public Git unless the dataset owner has approved them.

## Third-party services and LLMs

Do not send audio or participant-level information to an external LLM by default. If optional text-only post-processing is used, send only the minimum necessary text after reviewing the applicable data governance rules. Keep model hypotheses, LLM suggestions, and verified human references in separate fields.
