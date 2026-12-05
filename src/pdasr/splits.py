from __future__ import annotations

import random
from collections import defaultdict
from typing import Iterable


def _validate_ratios(train: float, validation: float, test: float) -> None:
    if any(value <= 0 for value in (train, validation, test)):
        raise ValueError("All split ratios must be positive.")
    if abs(train + validation + test - 1.0) > 1e-8:
        raise ValueError("Split ratios must sum to 1.0.")


def _balanced_group_assignment(groups: dict[str, list[dict[str, str]]], ratios: dict[str, float], rng: random.Random) -> dict[str, str]:
    names = list(groups)
    rng.shuffle(names)
    names.sort(key=lambda name: len(groups[name]), reverse=True)
    total = sum(len(items) for items in groups.values())
    targets = {part: total * ratio for part, ratio in ratios.items()}
    counts = {part: 0 for part in ratios}
    assignment = {}
    for name in names:
        size = len(groups[name])
        part = max(ratios, key=lambda key: (targets[key] - counts[key], ratios[key]))
        assignment[name] = part
        counts[part] += size
    return assignment


def _group_rows(rows: list[dict[str, str]], key_fn) -> dict[str, list[dict[str, str]]]:
    groups = defaultdict(list)
    for row in rows:
        groups[str(key_fn(row))].append(row)
    return dict(groups)


def split_rows(
    rows: Iterable[dict[str, str]],
    train: float = 0.70,
    validation: float = 0.15,
    test: float = 0.15,
    strategy: str = "pdsds_card_grouped",
    seed: int = 42,
) -> list[dict[str, str]]:
    """Create reproducible per-speaker splits with corpus-specific leakage controls."""
    data = [dict(row) for row in rows]
    if not data:
        raise ValueError("No manifest rows supplied.")
    rng = random.Random(seed)

    if strategy == "uaspeech_b1b3_b2":
        if any((r.get("dataset") or "").lower() not in {"ua_speech", "uaspeech"} for r in data):
            raise ValueError("uaspeech_b1b3_b2 can only be used with UA-Speech rows.")
        by_speaker = defaultdict(list)
        for row in data:
            by_speaker[row["speaker_id"]].append(row)
        for speaker, speaker_rows in by_speaker.items():
            b2 = [r for r in speaker_rows if r.get("block_id", "").upper() == "B2"]
            pool = [r for r in speaker_rows if r.get("block_id", "").upper() in {"B1", "B3"}]
            invalid = [r for r in speaker_rows if r.get("block_id", "").upper() not in {"B1", "B2", "B3"}]
            if invalid or not b2 or not pool:
                raise ValueError(f"{speaker}: expected B1, B2 and B3 rows; check block_id.")
            groups = _group_rows(
                pool,
                lambda r: r.get("recording_group_id") or r.get("split_group") or
                f'{r.get("block_id")}_{r.get("word_id") or r.get("prompt_id")}'
            )
            if len(groups) < 2:
                raise ValueError(f"{speaker}: need at least two B1/B3 production groups for validation.")
            val_fraction = validation  # fraction of the B1+B3 pool; B2 remains the complete test block
            assignment = _balanced_group_assignment(
                groups, {"train": 1.0 - val_fraction, "validation": val_fraction}, rng
            )
            for group, group_rows in groups.items():
                for row in group_rows:
                    row["split"] = assignment[group]
            for row in b2:
                row["split"] = "test"
    else:
        _validate_ratios(train, validation, test)
        if strategy not in {"pdsds_card_grouped", "grouped_by_prompt", "utterance_random"}:
            raise ValueError(f"Unknown split strategy: {strategy}")
        _validate_ratios(train, validation, test)
        by_speaker = defaultdict(list)
        for row in data:
            by_speaker[(row.get("dataset", ""), row.get("speaker_id", ""))].append(row)
        for (_, speaker), speaker_rows in by_speaker.items():
            if strategy == "utterance_random":
                groups = _group_rows(speaker_rows, lambda r: r.get("utterance_id"))
            else:
                def group_key(row):
                    if (row.get("task_type") or "").lower() in {"spontaneous", "spontaneous speech"}:
                        return row.get("take_id") or row.get("utterance_id")
                    return row.get("card_id") or row.get("prompt_id") or row.get("split_group") or row.get("utterance_id")
                groups = _group_rows(speaker_rows, group_key)
            if len(groups) < 3:
                raise ValueError(f"{speaker}: fewer than three independent split groups.")
            assignment = _balanced_group_assignment(groups, {"train": train, "validation": validation, "test": test}, rng)
            for group, group_rows in groups.items():
                for row in group_rows:
                    row["split"] = assignment[group]

    for row in data:
        row["split_strategy"] = strategy
        row["split_seed"] = str(seed)
    validate_no_group_leakage(data, strategy)
    return data


def validate_no_group_leakage(rows: list[dict[str, str]], strategy: str) -> None:
    seen = defaultdict(set)
    for row in rows:
        if strategy == "uaspeech_b1b3_b2":
            group = row.get("recording_group_id") or row.get("split_group") or row.get("utterance_id")
        elif (row.get("task_type") or "").lower() in {"spontaneous", "spontaneous speech"}:
            group = row.get("take_id") or row.get("utterance_id")
        else:
            group = row.get("card_id") or row.get("prompt_id") or row.get("split_group") or row.get("utterance_id")
        key = (row.get("dataset"), row.get("speaker_id"), group)
        seen[key].add(row.get("split"))
    leaked = [key for key, splits in seen.items() if len(splits) > 1]
    if leaked:
        raise ValueError(f"Split leakage detected for {len(leaked)} groups.")


def summarize_splits(rows: Iterable[dict[str, str]]) -> dict[str, dict[str, int]]:
    result = {}
    for row in rows:
        key = f'{row.get("dataset","")}::{row.get("speaker_id","")}'
        part = row.get("split", "unspecified")
        result.setdefault(key, {"train": 0, "validation": 0, "test": 0, "total": 0})
        result[key][part] = result[key].get(part, 0) + 1
        result[key]["total"] += 1
    return result
