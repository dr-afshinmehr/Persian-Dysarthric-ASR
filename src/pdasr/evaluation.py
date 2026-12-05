from __future__ import annotations

import csv
from collections import defaultdict
from pathlib import Path

from pdasr.metrics.error_rates import error_counts


def score_prediction_rows(rows, language_by_dataset=None):
    language_by_dataset = language_by_dataset or {"pdsds": "fa", "ua_speech": "en", "uaspeech": "en"}
    buckets = defaultdict(lambda: {"utterances": 0, "word_errors": 0, "reference_words": 0,
                                   "char_errors": 0, "reference_chars": 0,
                                   "post_word_errors": 0, "post_char_errors": 0,
                                   "post_reference_words": 0, "post_reference_chars": 0})
    for row in rows:
        if (row.get("reference_status") or "").strip() != "verified":
            continue
        ref = (row.get("reference_text") or row.get("transcript_reference") or "").strip()
        if not ref:
            continue
        dataset, speaker = row.get("dataset", ""), row.get("speaker_id", "")
        task = row.get("task_type", "all") or "all"
        lang = language_by_dataset.get(dataset, "fa")
        we, nw = error_counts(ref, row.get("prediction_text", ""), "word", lang)
        ce, nc = error_counts(ref, row.get("prediction_text", ""), "char", lang)
        bucket = buckets[(dataset, speaker, task)]
        bucket["utterances"] += 1
        bucket["word_errors"] += we
        bucket["reference_words"] += nw
        bucket["char_errors"] += ce
        bucket["reference_chars"] += nc
        post = (row.get("postprocessed_text") or "").strip()
        if post:
            pwe, pnw = error_counts(ref, post, "word", lang)
            pce, pnc = error_counts(ref, post, "char", lang)
            bucket["post_word_errors"] += pwe
            bucket["post_char_errors"] += pce
            bucket["post_reference_words"] += pnw
            bucket["post_reference_chars"] += pnc
    output = []
    for (dataset, speaker, task), b in sorted(buckets.items()):
        output.append({
            "dataset": dataset, "speaker_id": speaker, "task_type": task, **b,
            "wer": b["word_errors"] / b["reference_words"] if b["reference_words"] else 0.0,
            "cer": b["char_errors"] / b["reference_chars"] if b["reference_chars"] else 0.0,
            "postprocessed_wer": b["post_word_errors"] / b["post_reference_words"] if b["post_reference_words"] else 0.0,
            "postprocessed_cer": b["post_char_errors"] / b["post_reference_chars"] if b["post_reference_chars"] else 0.0,
        })
    return output


def score_prediction_file(input_csv, output_csv):
    with Path(input_csv).open("r", encoding="utf-8-sig", newline="") as f:
        rows = list(csv.DictReader(f))
    result = score_prediction_rows(rows)
    target = Path(output_csv)
    target.parent.mkdir(parents=True, exist_ok=True)
    fields = list(result[0]) if result else ["dataset", "speaker_id", "task_type", "utterances", "wer", "cer"]
    with target.open("w", encoding="utf-8-sig", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=fields)
        writer.writeheader()
        writer.writerows(result)
    return result
