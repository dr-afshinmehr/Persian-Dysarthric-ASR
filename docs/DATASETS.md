# Dataset notes

## PDSDS

Private Persian dysarthric-speech collection associated with https://pdsds.ir. Public code contains no speech files or participant-level records. The current local research phase begins with eight speakers who have completed the required cards; the framework can support additional speakers later without changing the schema.

The card taxonomy must be supplied from the approved PDSDS card table. Public templates contain column names only, not actual participant recordings or private file paths.

Card types:
- Cards 1–100 are prompted tasks, with card 96 designated counting.
- Card 101 is spontaneous speech.
- `task_categories` and `task_type` are separate metadata dimensions.

## UA-Speech

Universal Access Speech Corpus. The corpus includes dysarthric speakers with cerebral palsy and control speakers. In this project, the dysarthric-speaker data are used for speaker-dependent experiments. Control speakers are not silently mixed into dysarthric-speaker training.

Filename convention documented in the received README:
`<participant>_<block>_<word>_<microphone>.wav`

The MLF and `speaker_wordlist.xls` are corpus documentation and must be interpreted under the received version's licence. M2–M8 microphone suffixes should be grouped by the shared production stem. Microphone 1 may be a synchronization channel and is not assumed to be a speech channel.


## Public PDSDS task taxonomy

`data/metadata/pdsds_card_taxonomy.csv` contains the 101 card identifiers, task types, task categories and prompt/reference text supplied for the card tasks. It contains no speaker, patient or recording metadata. Card 96 and card 101 intentionally have blank `transcript_reference` values: card 96 requires a verified spoken counting transcript, while card 101 requires independent human transcription of each spontaneous take.
