# UA-Speech MLF inspection note

The user-supplied `CM04_word.mlf` was parsed locally during development of this version.

Observed in that file:
- 3,825 label entries.
- 1,275 entries in each of B1, B2 and B3.
- 255 distinct word/task IDs.
- Five microphone suffixes in the supplied MLF: M3, M5, M6, M7 and M8.
- Each `(block, word_id)` group has five microphone entries in this sample.
- Example: `CM04_B1_C1_M5.lab`, `CM04_B2_C1_M6.lab` and `CM04_B3_C1_M7.lab` all map to `COMMAND`.

Interpretation:
- B1/B2/B3 contain repeated recordings of the same lexical inventory across separate blocks.
- These are separate production recordings, not a single waveform split into three pieces.
- Group all microphone variants for the same speaker/block/word ID.
- The conventional B1+B3/B2 protocol is a block-level evaluation, not a lexically disjoint evaluation.
- Confirm the MLF format and microphone availability against the full distribution before building the final UA manifest.
