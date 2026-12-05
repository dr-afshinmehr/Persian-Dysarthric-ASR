from __future__ import annotations
import argparse, json
from pdasr.data.manifest import read_manifest, write_manifest, validate_manifest_rows
from pdasr.data.pdsds import prepare_pdsds_manifest
from pdasr.data.uaspeech import build_uaspeech_manifest
from pdasr.splits import split_rows, summarize_splits
from pdasr.evaluation import score_prediction_file
from pdasr.audio.stereo import prepare_tree


def main():
    p=argparse.ArgumentParser(prog="pdasr",description="Speaker-dependent dysarthric ASR research tools")
    sub=p.add_subparsers(dest="cmd",required=True)
    q=sub.add_parser("prepare-pdsds"); q.add_argument("--sheet",required=True); q.add_argument("--audio-root",required=True)
    q.add_argument("--speaker-id",required=True); q.add_argument("--taxonomy"); q.add_argument("--output",required=True)
    q=sub.add_parser("prepare-uaspeech"); q.add_argument("--audio-root",required=True); q.add_argument("--mlf",required=True)
    q.add_argument("--speaker-id",required=True); q.add_argument("--output",required=True)
    q=sub.add_parser("make-splits"); q.add_argument("--input",required=True); q.add_argument("--output",required=True)
    q.add_argument("--strategy",choices=["pdsds_card_grouped","uaspeech_b1b3_b2","utterance_random"],required=True)
    q.add_argument("--train",type=float,default=.70); q.add_argument("--validation",type=float,default=.15)
    q.add_argument("--test",type=float,default=.15); q.add_argument("--seed",type=int,default=42)
    q=sub.add_parser("validate-manifest"); q.add_argument("--input",required=True); q.add_argument("--check-audio",action="store_true")
    q=sub.add_parser("prepare-audio"); q.add_argument("--input-root",required=True); q.add_argument("--output-root",required=True)
    q.add_argument("--target-sr",type=int,default=16000); q.add_argument("--channel",type=int); q.add_argument("--trim-outer-silence",action="store_true")
    q=sub.add_parser("evaluate"); q.add_argument("--input",required=True); q.add_argument("--output",required=True)
    a=p.parse_args()
    if a.cmd=="prepare-pdsds":
        rows=prepare_pdsds_manifest(a.sheet,a.audio_root,a.speaker_id,taxonomy_path=a.taxonomy)
        write_manifest(rows,a.output); print(f"Wrote {len(rows)} rows: {a.output}")
    elif a.cmd=="prepare-uaspeech":
        rows=build_uaspeech_manifest(a.audio_root,a.mlf,a.speaker_id)
        write_manifest(rows,a.output); print(f"Wrote {len(rows)} rows: {a.output}")
    elif a.cmd=="make-splits":
        rows=read_manifest(a.input); errors=validate_manifest_rows(rows)
        if errors: raise SystemExit("Manifest errors: "+"; ".join(errors[:10]))
        result=split_rows(rows,a.train,a.validation,a.test,a.strategy,a.seed)
        write_manifest(result,a.output); print(json.dumps(summarize_splits(result),ensure_ascii=False,indent=2))
    elif a.cmd=="validate-manifest":
        errors=validate_manifest_rows(read_manifest(a.input),a.check_audio)
        print("\n".join(errors) if errors else "Manifest validation passed.")
        if errors: raise SystemExit(2)
    elif a.cmd=="prepare-audio":
        n=prepare_tree(a.input_root,a.output_root,a.target_sr,a.channel,a.trim_outer_silence)
        print(f"Prepared {n} files; originals unchanged.")
    elif a.cmd=="evaluate":
        result=score_prediction_file(a.input,a.output); print(json.dumps(result,ensure_ascii=False,indent=2))


if __name__=="__main__": main()
