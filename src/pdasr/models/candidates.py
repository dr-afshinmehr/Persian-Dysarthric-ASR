CANDIDATE_BACKBONES = {
    "hubert": "HuBERT encoder with CTC head (initial baseline)",
    "wav2vec2": "wav2vec 2.0 encoder with CTC head (future comparison)",
    "whisper": "Whisper encoder-decoder baseline (future comparison)",
}


def get_candidate_names():
    return sorted(CANDIDATE_BACKBONES)
