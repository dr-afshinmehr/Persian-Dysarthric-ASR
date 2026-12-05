from pdasr.data.uaspeech import parse_uaspeech_filename


def test_parse_ua_filename():
    row=parse_uaspeech_filename("M04_B2_C1_M7.wav")
    assert row=={"speaker":"M04","block":"B2","word":"C1","mic":"M7"}
