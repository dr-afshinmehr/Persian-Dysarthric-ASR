# Evaluation

Prediction CSV schema:

`dataset,speaker_id,utterance_id,task_type,reference_text,reference_status,prediction_text,postprocessed_text`

Only `reference_status=verified` rows are scored. Report:
- WER and CER for raw model hypotheses.
- WER and CER for postprocessed hypotheses as a separate condition.
- per-speaker and per-task results.
- counts of scored utterances and reference tokens/characters.

For PDSDS, use Persian text normalisation (Arabic Yeh/Kaf harmonisation, diacritic removal and declared punctuation policy). Preserve the unnormalised strings in source manifests. Human review is required for spontaneous card 101 and any mismatch between prompted text and actual speech.
