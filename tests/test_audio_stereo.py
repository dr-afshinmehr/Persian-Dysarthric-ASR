import numpy as np
import soundfile as sf
from pdasr.audio.stereo import inspect_stereo, choose_channel, prepare_audio_file


def test_stereo_inspection_and_channel_choice(tmp_path):
    sr=16000
    x=np.sin(2*np.pi*220*np.arange(sr)/sr).astype("float32")*.2
    audio=np.column_stack([x,np.zeros_like(x)])
    src=tmp_path/"stereo.wav"; sf.write(src,audio,sr)
    report=inspect_stereo(src)
    assert report["channels"]==2
    assert choose_channel(report)==0
    out=tmp_path/"mono.wav"
    audit=prepare_audio_file(src,out,target_sr=8000)
    y,rate=sf.read(out)
    assert rate==8000 and y.ndim==1
    assert audit["selected_channel"]==0
