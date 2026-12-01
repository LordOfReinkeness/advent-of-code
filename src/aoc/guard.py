"""Decides whether a value may be submitted."""
import json
import re
from datetime import datetime, timedelta, timezone
from pathlib import Path

from aoc.puzzle import PuzzleId

NUMBER_WORDS = {'one': 1, 'two': 2, 'three': 3, 'four': 4, 'five': 5,
                'six': 6, 'seven': 7, 'eight': 8, 'nine': 9, 'ten': 10}


def placeholder(puzzle: PuzzleId) -> str:
    """What an untouched solution returns."""
    return f'AOC {puzzle.year} day {puzzle.day} part {puzzle.part}'


def refuse_value(puzzle: PuzzleId, value: object) -> str | None:
    """Return why this can't be an answer at all, or None."""
    if value is None:
        return 'the solution returned None'
    text = str(value).strip()
    if not text:
        return 'the solution returned an empty value'
    if text == placeholder(puzzle):
        return 'the solution still returns the template text'
    return None


def parse_wait(text: str) -> timedelta | None:
    """Understands "one minute", "5 minutes" and "4m 32s"."""
    text = text.strip().lower()
    match = re.fullmatch(r'(?:(\d+)h)?\s*(?:(\d+)m)?\s*(?:(\d+)s)?', text)
    if match and any(match.groups()):
        hours, minutes, seconds = (int(group or 0) for group in match.groups())
        return timedelta(hours=hours, minutes=minutes, seconds=seconds)

    match = re.fullmatch(r'(\w+) (second|minute|hour)s?', text)
    if not match:
        return None
    word, unit = match.groups()
    number = int(word) if word.isdecimal() else NUMBER_WORDS.get(word)
    return timedelta(**{unit + 's': number}) if number else None


class Cooldown:
    """Remembers how long AoC wants us to wait. Only a convenience: AoC checks this too."""

    def __init__(self, path: Path):
        self.path = path

    def start(self, puzzle: PuzzleId, wait: str, now: datetime | None = None) -> None:
        duration = parse_wait(wait)
        if duration is None:
            return
        until = (now or datetime.now(timezone.utc)) + duration
        entries = self._read()
        entries[str(puzzle)] = until.isoformat(timespec='seconds')
        self.path.parent.mkdir(exist_ok=True)
        self.path.write_text(json.dumps(entries, indent=2) + '\n', encoding='utf-8')

    def remaining(self, puzzle: PuzzleId, now: datetime | None = None) -> timedelta | None:
        try:
            until = datetime.fromisoformat(self._read()[str(puzzle)])
            left = until - (now or datetime.now(timezone.utc))
        except (KeyError, TypeError, ValueError):
            return None
        if left <= timedelta(0):
            return None
        return timedelta(seconds=int(left.total_seconds()) + 1)

    def _read(self) -> dict:
        try:
            entries = json.loads(self.path.read_text(encoding='utf-8'))
        except (FileNotFoundError, ValueError):
            return {}
        return entries if isinstance(entries, dict) else {}
