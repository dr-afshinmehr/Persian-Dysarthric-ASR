"""Minimal HuBERT-CTC fine-tuning entry point; requires verified manifest and local audio."""
from __future__ import annotations
import argparse, csv, json
from pathlib import Path
import numpy as np
import soundfile as sf
import torch
from torch.utils.data import Dataset
from pdasr.models.augmentation import augment_waveform
from transformers import (HubertForCTC, Wav2Vec2CTCTokenizer, Wav2Vec2FeatureExtractor,
                          Wav2Vec2Processor, Trainer, TrainingArguments)


class ManifestSpeechDataset(Dataset):
    def __init__(self, rows, processor, sample_rate=16000, augment=False, seed=42):
        self.rows, self.processor, self.sample_rate, self.augment, self.seed = rows, processor, sample_rate, augment, seed

    def __len__(self): return len(self.rows)

    def __getitem__(self, idx):
        row = self.rows[idx]
        audio, sr = sf.read(row["audio_path"], dtype="float32", always_2d=True)
        if audio.shape[1] > 1:
            audio = audio[:, 0]  # Preprocessing should already have selected the QC-approved channel.
        else:
            audio = audio[:, 0]
        if sr != self.sample_rate:
            raise ValueError(f"{row['audio_path']} is {sr} Hz; run pdasr prepare-audio first.")
        if self.augment:
            audio = augment_waveform(audio, probability=0.25, seed=self.seed + idx)
        inputs = self.processor(audio, sampling_rate=self.sample_rate, return_tensors="pt")
        text = row.get("transcript_reference") or row.get("reference_text") or ""
        if row.get("reference_status") != "verified" or not text:
            raise ValueError(f"Training row {row.get('utterance_id')} lacks a verified reference.")
        with self.processor.as_target_processor():
            labels = self.processor(text, return_tensors="pt").input_ids
        return {"input_values": inputs.input_values[0], "labels": labels[0]}


class CTCollator:
    def __init__(self, processor): self.processor = processor
    def __call__(self, features):
        inputs = [{"input_values": f["input_values"]} for f in features]
        labels = [{"input_ids": f["labels"]} for f in features]
        batch = self.processor.pad(inputs, padding=True, return_tensors="pt")
        with self.processor.as_target_processor():
            label_batch = self.processor.pad(labels, padding=True, return_tensors="pt")
        label_ids = label_batch.input_ids.masked_fill(label_batch.attention_mask.ne(1), -100)
        batch["labels"] = label_ids
        return batch


def main():
    p=argparse.ArgumentParser()
    p.add_argument("--manifest", required=True); p.add_argument("--vocab", required=True)
    p.add_argument("--output-dir", required=True); p.add_argument("--pretrained", default="facebook/hubert-base-ls960")
    p.add_argument("--speaker-id", required=True); p.add_argument("--epochs", type=int, default=20)
    p.add_argument("--batch-size", type=int, default=4); p.add_argument("--learning-rate", type=float, default=3e-5)
    p.add_argument("--sample-rate", type=int, default=16000); p.add_argument("--seed", type=int, default=42)
    p.add_argument("--no-augmentation", action="store_true",
                   help="Disable mild train-only gain/noise augmentation for an ablation run.")
    a=p.parse_args()
    with Path(a.manifest).open("r", encoding="utf-8-sig", newline="") as f:
        rows=[r for r in csv.DictReader(f) if r.get("speaker_id")==a.speaker_id]
    train=[r for r in rows if r.get("split")=="train"]
    val=[r for r in rows if r.get("split")=="validation"]
    if not train or not val: raise SystemExit("Manifest must contain train and validation rows for this speaker.")
    tokenizer=Wav2Vec2CTCTokenizer(a.vocab, unk_token="[UNK]", pad_token="[PAD]", word_delimiter_token="|")
    extractor=Wav2Vec2FeatureExtractor(feature_size=1, sampling_rate=a.sample_rate, padding_value=0.0,
                                       do_normalize=True, return_attention_mask=True)
    processor=Wav2Vec2Processor(feature_extractor=extractor, tokenizer=tokenizer)
    model=HubertForCTC.from_pretrained(a.pretrained, vocab_size=len(tokenizer),
                                       pad_token_id=tokenizer.pad_token_id,
                                       ctc_loss_reduction="mean", ignore_mismatched_sizes=True)
    model.freeze_feature_encoder()
    train_ds=ManifestSpeechDataset(train, processor, a.sample_rate, augment=not a.no_augmentation, seed=a.seed)
    val_ds=ManifestSpeechDataset(val, processor, a.sample_rate, augment=False, seed=a.seed)
    args=TrainingArguments(output_dir=a.output_dir, per_device_train_batch_size=a.batch_size,
        per_device_eval_batch_size=a.batch_size, learning_rate=a.learning_rate, num_train_epochs=a.epochs,
        evaluation_strategy="epoch", save_strategy="epoch", logging_strategy="steps", logging_steps=25,
        save_total_limit=2, load_best_model_at_end=True, metric_for_best_model="eval_loss",
        greater_is_better=False, fp16=torch.cuda.is_available(), seed=a.seed, report_to="none")
    trainer=Trainer(model=model, args=args, train_dataset=train_ds, eval_dataset=val_ds,
                    data_collator=CTCollator(processor), tokenizer=processor)
    trainer.train()
    trainer.save_model(a.output_dir); processor.save_pretrained(a.output_dir)
    Path(a.output_dir,"run_metadata.json").write_text(json.dumps({"speaker_id":a.speaker_id,
        "pretrained":a.pretrained,"seed":a.seed,"epochs":a.epochs,"augmentation":not a.no_augmentation,
        "manifest":str(Path(a.manifest).name)},
        indent=2),encoding="utf-8")


if __name__=="__main__": main()
