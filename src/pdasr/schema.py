from __future__ import annotations

from dataclasses import asdict, dataclass
from typing import Any

MANIFEST_FIELDS = [
    "dataset", "utterance_id", "speaker_id", "audio_path", "prompt_id", "split_group",
    "task_type", "task_categories", "card_id", "take_id", "transcript_reference",
    "reference_text", "reference_status", "block_id", "word_id", "microphone_id",
    "recording_group_id", "source_sample_rate_hz", "split", "split_strategy", "split_seed",
]
REQUIRED_FIELDS = {"dataset", "utterance_id", "speaker_id", "audio_path", "task_type"}


@dataclass(slots=True)
class ManifestRecord:
    dataset: str
    utterance_id: str
    speaker_id: str
    audio_path: str
    prompt_id: str = ""
    split_group: str = ""
    task_type: str = "prompted_task"
    task_categories: str = ""
    card_id: str = ""
    take_id: str = ""
    transcript_reference: str = ""
    reference_text: str = ""
    reference_status: str = "pending_review"
    block_id: str = ""
    word_id: str = ""
    microphone_id: str = ""
    recording_group_id: str = ""
    source_sample_rate_hz: str = ""
    split: str = ""
    split_strategy: str = ""
    split_seed: str = ""

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)
