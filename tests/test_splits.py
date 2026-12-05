from collections import defaultdict
from pdasr.splits import split_rows


def test_pdsds_card_takes_stay_together_and_spontaneous_takes_can_split():
    rows=[]
    for card in range(1,21):
        for take in range(3):
            rows.append({"dataset":"pdsds","speaker_id":"speaker_001_CP101",
                         "utterance_id":f"c{card}_t{take}","card_id":str(card),
                         "prompt_id":f"card_{card}","take_id":f"t{take}",
                         "task_type":"prompted_task","audio_path":"x"})
    for take in range(12):
        rows.append({"dataset":"pdsds","speaker_id":"speaker_001_CP101",
                     "utterance_id":f"sp{take}","card_id":"101","take_id":f"sp{take}",
                     "prompt_id":"card_101","task_type":"spontaneous","audio_path":"x"})
    out=split_rows(rows,seed=7)
    grouped=defaultdict(set)
    for r in out:
        key=r["take_id"] if r["task_type"]=="spontaneous" else r["card_id"]
        grouped[key].add(r["split"])
    assert all(len(v)==1 for v in grouped.values())
    assert len({r["split"] for r in out if r["task_type"]=="spontaneous"})==3


def test_ua_protocol_keeps_microphones_together_and_b2_test_only():
    rows=[]
    for block in ("B1","B2","B3"):
        for word in range(1,31):
            group=f"M04_{block}_CW{word}"
            for mic in ("M3","M5","M6","M7","M8"):
                rows.append({"dataset":"ua_speech","speaker_id":"M04","utterance_id":f"{group}_{mic}",
                             "block_id":block,"word_id":f"CW{word}","prompt_id":f"CW{word}",
                             "recording_group_id":group,"task_type":"isolated_word","audio_path":"x"})
    out=split_rows(rows,strategy="uaspeech_b1b3_b2",seed=42)
    by_group=defaultdict(set)
    for r in out: by_group[r["recording_group_id"]].add(r["split"])
    assert all(len(v)==1 for v in by_group.values())
    assert all(r["split"]=="test" for r in out if r["block_id"]=="B2")
    assert all(r["split"] in {"train","validation"} for r in out if r["block_id"] in {"B1","B3"})
