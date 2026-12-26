from __future__ import annotations

import hashlib
from dataclasses import dataclass
from pathlib import Path
from typing import Iterable

from duplicate_blocks_files import normalize_lines


@dataclass(frozen=True)
class Occurrence:
    path: str
    line: int


@dataclass(frozen=True)
class DuplicateGroup:
    locations: list[Occurrence]

    @property
    def occurrence_count(self) -> int:
        return len(self.locations)

    @property
    def distinct_file_count(self) -> int:
        return len({occurrence.path for occurrence in self.locations})


def window_hash(window: str) -> str:
    return hashlib.sha1(window.encode("utf-8", errors="ignore")).hexdigest()


def find_duplicates(
    files: list[Path], root: Path, min_lines: int, min_chars: int
) -> dict[str, list[Occurrence]]:
    # Keep first-seen order for tied scores, but allocate a list only on a repeat.
    index: dict[str, Occurrence | list[Occurrence]] = {}
    for path in files:
        for block_hash, occurrence in duplicate_windows_for_file(path, root, min_lines, min_chars):
            previous = index.get(block_hash)
            if previous is None:
                index[block_hash] = occurrence
            elif isinstance(previous, list):
                previous.append(occurrence)
            else:
                index[block_hash] = [previous, occurrence]
    return {key: hits for key, hits in index.items() if isinstance(hits, list)}


def duplicate_windows_for_file(
    path: Path, root: Path, min_lines: int, min_chars: int
) -> Iterable[tuple[str, Occurrence]]:
    norm_lines, line_numbers = normalize_lines(path)
    rel = str(path.relative_to(root))

    for start, window in enumerate(windows(norm_lines, min_lines)):
        # Each start maps to a distinct original line, including within one file.
        joined = "\n".join(window)
        if len(joined) >= min_chars:
            yield window_hash(joined), Occurrence(path=rel, line=line_numbers[start])


def windows(lines: list[str], size: int) -> Iterable[list[str]]:
    stop = max(0, len(lines) - size + 1)
    return (lines[start : start + size] for start in range(stop))


def ranked_duplicate_groups(matches: dict[str, list[Occurrence]]) -> list[DuplicateGroup]:
    groups = []
    for occurrences in matches.values():
        unique = set(occurrences)
        if len(unique) >= 2:
            groups.append(DuplicateGroup(sorted(unique, key=occurrence_key)))
    return sorted(groups, key=score_group, reverse=True)


def occurrence_key(occurrence: Occurrence) -> tuple[str, int]:
    return occurrence.path, occurrence.line


def score_group(group: DuplicateGroup) -> tuple[int, int]:
    return (group.occurrence_count, group.distinct_file_count)
