from __future__ import annotations

import re
import unicodedata

_DIACRITICS = re.compile(r"[\u064B-\u065F\u0670\u06D6-\u06ED]")
_PUNCTUATION = re.compile(r"[\u060C\u061B\u061F.,!?؛:،؟…\-–—()\[\]{}\"'“”‘’]")


def normalize_text(text: str, language: str = "fa", remove_punctuation: bool = True) -> str:
    text = unicodedata.normalize("NFC", text or "")
    if language.lower().startswith(("fa", "ar")):
        text = text.replace("ي", "ی").replace("ك", "ک").replace("ـ", "")
        text = _DIACRITICS.sub("", text)
    if remove_punctuation:
        text = _PUNCTUATION.sub(" ", text)
    return " ".join(text.split())


def _edit_distance(ref: list[str], hyp: list[str]) -> int:
    previous = list(range(len(hyp) + 1))
    for i, a in enumerate(ref, 1):
        current = [i]
        for j, b in enumerate(hyp, 1):
            current.append(min(current[j-1]+1, previous[j]+1, previous[j-1]+(a != b)))
        previous = current
    return previous[-1]


def error_counts(reference: str, hypothesis: str, unit: str = "word", language: str = "fa"):
    ref_text, hyp_text = normalize_text(reference, language), normalize_text(hypothesis, language)
    if unit == "word":
        ref, hyp = ref_text.split(), hyp_text.split()
    elif unit == "char":
        ref, hyp = list(ref_text.replace(" ", "")), list(hyp_text.replace(" ", ""))
    else:
        raise ValueError("unit must be 'word' or 'char'")
    return _edit_distance(ref, hyp), len(ref)


def wer(reference: str, hypothesis: str, language: str = "fa") -> float:
    errors, n = error_counts(reference, hypothesis, "word", language)
    return errors / n if n else (0.0 if not normalize_text(hypothesis, language) else float("inf"))


def cer(reference: str, hypothesis: str, language: str = "fa") -> float:
    errors, n = error_counts(reference, hypothesis, "char", language)
    return errors / n if n else (0.0 if not normalize_text(hypothesis, language) else float("inf"))
