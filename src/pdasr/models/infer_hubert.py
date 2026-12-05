from __future__ import annotations
import argparse, csv
from pathlib import Path
import soundfile as sf
import torch
from transformers import HubertForCTC, Wav2Vec2Processor


def main():
    p=argparse.ArgumentParser()
    p.add_argument("--model-dir",required=True); p.add_argument("--manifest",required=True)
    p.add_argument("--speaker-id",required=True); p.add_argument("--split",default="test")
    p.add_argument("--output",required=True); p.add_argument("--sample-rate",type=int,default=16000)
    a=p.parse_args()
    processor=Wav2Vec2Processor.from_pretrained(a.model_dir)
    model=HubertForCTC.from_pretrained(a.model_dir)
    device="cuda" if torch.cuda.is_available() else "cpu"; model.to(device).eval()
    with Path(a.manifest).open("r",encoding="utf-8-sig",newline="") as f:
        rows=[r for r in csv.DictReader(f) if r.get("speaker_id")==a.speaker_id and r.get("split")==a.split]
    out=[]
    for row in rows:
        audio,sr=sf.read(row["audio_path"],dtype="float32",always_2d=True)
        audio=audio[:,0]
        if sr!=a.sample_rate:
            raise ValueError(f"{row['audio_path']} is {sr} Hz; prepare audio at {a.sample_rate} Hz first.")
        inputs=processor(audio,sampling_rate=a.sample_rate,return_tensors="pt",padding=True)
        with torch.no_grad():
            logits=model(inputs.input_values.to(device)).logits
        pred=processor.batch_decode(torch.argmax(logits,dim=-1))[0]
        out.append({"dataset":row.get("dataset"),"speaker_id":a.speaker_id,
                    "utterance_id":row.get("utterance_id"),"task_type":row.get("task_type"),
                    "reference_text":row.get("transcript_reference") or row.get("reference_text"),
                    "reference_status":row.get("reference_status"),"prediction_text":pred,
                    "postprocessed_text":""})
    target=Path(a.output); target.parent.mkdir(parents=True,exist_ok=True)
    fields=["dataset","speaker_id","utterance_id","task_type","reference_text","reference_status",
            "prediction_text","postprocessed_text"]
    with target.open("w",encoding="utf-8-sig",newline="") as f:
        w=csv.DictWriter(f,fieldnames=fields); w.writeheader(); w.writerows(out)
    print(f"Wrote {len(out)} predictions to {target}")


if __name__=="__main__": main()
