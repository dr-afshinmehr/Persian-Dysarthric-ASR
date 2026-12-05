import csv
import soundfile as sf
import numpy as np
from pdasr.audio.scan import scan_audio


def test_scanner_enriches_card_metadata_without_absolute_paths_in_inventory(tmp_path):
    root=tmp_path/"voices"; speaker=root/"CP101"; speaker.mkdir(parents=True)
    wav=speaker/"CP101_20260101_1234_96.wav"
    sf.write(wav,np.zeros(1600,dtype="float32"),16000)
    manifest=tmp_path/"manifest.csv"
    with manifest.open("w",encoding="utf-8",newline="") as f:
        w=csv.DictWriter(f,fieldnames=["audio_path","speaker_id","card_id","take_id","task_type",
                                       "task_categories","transcript_reference"])
        w.writeheader()
        w.writerow({"audio_path":str(wav),"speaker_id":"speaker_001_CP101","card_id":"96",
                    "take_id":"take_01","task_type":"counting","task_categories":"Linguistics",
                    "transcript_reference":""})
    out=tmp_path/"reports"
    scan_audio(root,"pdsds",out,True,manifest_csv=manifest)
    with (out/"audio_inventory.csv").open("r",encoding="utf-8-sig",newline="") as f:
        row=next(csv.DictReader(f))
    assert row["speaker_id_anon"]=="speaker_001_CP101"
    assert row["file_id"]=="file_id_"+wav.name
    assert row["card_id"]=="96" and row["take_id"]=="take_01"
    assert row["task_type"]=="counting" and row["task_categories"]=="Linguistics"
    assert str(root) not in str(row)
    assert (out/"audio_issues.csv").exists()
