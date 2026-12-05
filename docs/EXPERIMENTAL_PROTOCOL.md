# Experimental protocol (version 0.3.0)

## 1. General paradigm

The project is **speaker-dependent**. Each speaker is treated as an independent experiment. A model trained for one speaker must not be described as speaker-independent. PDSDS and UA-Speech are processed and evaluated separately.

## 2. PDSDS

### 2.1 Split unit

For prompted tasks (cards 1–100), `card_id` is the split group. Every take of a given card by a given speaker stays in exactly one partition. This prevents repeated recordings of the same prompt from crossing train/validation/test.

Target ratios are 70% train, 15% validation and 15% test. Because cards are indivisible groups and the number of cards/takes differs, achieved ratios may differ slightly from targets. Save the seed and split manifest locally.

### 2.2 Card 96

Card 96 is a counting task (`task_type=counting`). It is not spontaneous speech. The prompt is “count from 1 to 10”; a verified transcript must be supplied/reviewed before WER/CER is calculated. A canonical transcript may be used only after checking what the speaker actually produced.

### 2.3 Card 101

Card 101 is spontaneous speech (`task_type=spontaneous`). There is no fixed prompt transcript. Each distinct recording take is an independent utterance group and may be assigned to train, validation or test. The audio must be transcribed by a qualified human/reviewer before reference-based WER/CER can be calculated. Do not score it against a blank reference or an LLM-invented transcript.

Because card 101 is a separate task condition, report its results separately from prompted cards. It is not a repeated version of another card.

### 2.4 Categories

Retain both `task_type` (the interaction/production mode) and `task_categories` (the project's semantic category: Linguistics, Expressing emotions, Conversation, Personal and daily needs, Home automation, Others). Do not infer category labels from transcript text when the approved card taxonomy is available.

## 3. UA-Speech

### 3.1 Fixed block protocol

- Training pool: B1 + B3.
- Validation: a deterministic, group-level subset carved from B1+B3.
- Test: B2 only.

The split is applied independently per speaker. The `uaspeech_b1b3_b2` strategy assigns B2 directly to test and divides B1+B3 production groups into train and validation.

### 3.2 Grouping unit

A production group is identified by `speaker_id + block_id + word_id` (or an equivalent stable utterance key). All microphone recordings belonging to that production group must remain together. Do not split microphone variants across partitions.

The same lexical word ID may occur in more than one block. Those are separate recorded productions in the corpus protocol, not the same waveform. This protocol is **not a lexical-disjoint evaluation**; it follows the conventional B1+B3/B2 block split. Do not describe it as a test of unseen vocabulary.

### 3.3 MLF and transcript mapping

The MLF maps recording labels to spoken words. Validate filename parsing and mapping against the exact distribution received. Do not assume all expected microphone channels exist. The supplied example MLF for M04 contains 3,825 entries, 1,275 per block, 255 word/task IDs, and five microphone suffixes (M3, M5, M6, M7, M8). This is a property of the supplied sample file, not a claim about every speaker or distribution version.

## 4. Metrics and reporting

- Calculate WER and CER only where the reference is verified.
- Report per-speaker, per-task and corpus-level speaker-macro summaries.
- Keep prompted and spontaneous conditions separate.
- Preserve raw acoustic-model hypotheses and any LLM-postprocessed hypotheses separately.
- For Persian, document Unicode normalisation, half-space handling, punctuation policy and tokenisation. Report character and word error rates under the same declared normalisation.
- Do not directly interpret Persian-vs-English WER as a language-neutral model comparison.

## 5. Reproducibility

Record model checkpoint, pretrained revision, tokenizer/vocabulary, random seed, split-manifest hash, preprocessing configuration, augmentation configuration, software versions, GPU, training arguments and evaluation normalisation. Never regenerate a split silently.
