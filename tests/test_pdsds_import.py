import csv
from pdasr.data.pdsds import prepare_pdsds_manifest


def test_card96_and_101_task_mapping(tmp_path):
    sheet=tmp_path/"speaker.csv"
    with sheet.open("w",encoding="utf-8-sig",newline="") as f:
        w=csv.DictWriter(f,fieldnames=["شماره کارت","متن کارت","مشخصات فایل","آدرس فایل"])
        w.writeheader()
        w.writerow({"شماره کارت":"96","متن کارت":"از 1 تا 10 بشمار","مشخصات فایل":"a.wav","آدرس فایل":"voices/CP101/a.wav"})
        w.writerow({"شماره کارت":"101","متن کارت":"*****","مشخصات فایل":"b.wav","آدرس فایل":"voices/CP101/b.wav"})
    rows=prepare_pdsds_manifest(sheet,tmp_path,"speaker_001_CP101")
    assert rows[0]["task_type"]=="counting"
    assert rows[0]["card_id"]=="96"
    assert rows[1]["task_type"]=="spontaneous"
    assert rows[1]["reference_status"]=="manual_transcription_required"
