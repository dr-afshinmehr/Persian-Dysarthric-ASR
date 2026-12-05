# Repository instructions for coding agents

- Preserve dataset privacy. Never inspect or upload audio unless the user explicitly asks and the local task requires it.
- Never add real audio, private manifests, participant characteristics, absolute paths, credentials, or local scan reports to Git.
- Keep PDSDS and UA-Speech experiments separate.
- The task is speaker-dependent: train/evaluate each speaker independently.
- PDSDS prompted cards are grouped by `card_id`; card 101 spontaneous takes are separate utterance groups and require human transcripts for scoring.
- UA-Speech uses B1+B3 as the training/validation pool and B2 as test. Group all microphones for one `speaker + block + word_id` production together. Validation is carved only from B1+B3.
- Do not claim the split is lexically disjoint: repeated word identities across blocks are part of the conventional protocol.
- Never silently replace human references with ASR or LLM output.
- Audio preprocessing must be conservative and auditable; preserve raw recordings and dysarthric speech characteristics.
- Run tests after code changes and document protocol-impacting changes.
