from __future__ import annotations
import argparse, json, csv
from pathlib import Path
from pdasr.metrics.error_rates import normalize_text


def build_vocab(manifest_csv, output_json, language="fa"):
    texts = []
    with Path(manifest_csv).open("r", encoding="utf-8-sig", newline="") as f:
        for row in csv.DictReader(f):
            if row.get("split") != "train":
                continue
            if row.get("reference_status") == "verified":
                text = row.get("transcript_reference") or row.get("reference_text") or ""
                texts.append(normalize_text(text, language))
    if not texts:
        raise ValueError("No verified training transcripts found. Create the split manifest first.")
    chars = sorted(set("".join(t.replace(" ", "|") for t in texts)))
    vocab = {ch: i for i, ch in enumerate(chars)}
    vocab["[UNK]"] = len(vocab)
    vocab["[PAD]"] = len(vocab)
    Path(output_json).parent.mkdir(parents=True, exist_ok=True)
    Path(output_json).write_text(json.dumps(vocab, ensure_ascii=False, indent=2), encoding="utf-8")
    return vocab


def main():
    p=argparse.ArgumentParser(); p.add_argument("--manifest", required=True); p.add_argument("--output", required=True)
    p.add_argument("--language", default="fa"); a=p.parse_args()
    print(f"Vocabulary size: {len(build_vocab(a.manifest,a.output,a.language))}")


if __name__ == "__main__": main()
