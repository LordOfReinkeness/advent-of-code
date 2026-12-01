"""The only module that reads or writes state.json."""
import json
import os
import re
from datetime import datetime, timedelta, timezone
from enum import StrEnum
from pathlib import Path

from aoc.errors import AocError
from aoc.puzzle import PuzzleId

VERSION = 2


class StateError(AocError):
    pass


class Result(StrEnum):
    CORRECT = 'correct'
    TOO_LOW = 'too_low'
    TOO_HIGH = 'too_high'
    WRONG = 'wrong'


def _now() -> str:
    return datetime.now(timezone.utc).isoformat(timespec='seconds')


def _as_int(value: str) -> int | None:
    return int(value) if re.fullmatch(r'-?[0-9]+', value) else None


class State:
    """Saves after every change. Existing records are never reset."""

    def __init__(self, path: Path, years: dict):
        self.path = path
        self._years = years

    @classmethod
    def load(cls, path: Path) -> 'State':
        path = Path(path)
        try:
            data = json.loads(path.read_text(encoding='utf-8'))
        except FileNotFoundError:
            return cls(path, {})
        except json.JSONDecodeError as error:
            raise StateError(f'{path} is not valid JSON: {error}') from error

        version = data.get('version') if isinstance(data, dict) else None
        if version != VERSION:
            raise StateError(f'{path} has unsupported version {version!r}, expected {VERSION}')
        return cls(path, data['years'])

    def _record(self, puzzle: PuzzleId) -> dict | None:
        days = self._years.get(str(puzzle.year), {})
        return days.get(str(puzzle.day), {}).get(str(puzzle.part))

    def is_known(self, puzzle: PuzzleId) -> bool:
        return self._record(puzzle) is not None

    def answer(self, puzzle: PuzzleId) -> str | None:
        record = self._record(puzzle)
        return record['answer'] if record else None

    def attempts(self, puzzle: PuzzleId) -> list[dict]:
        record = self._record(puzzle)
        return list(record['attempts']) if record else []

    def puzzles(self) -> list[PuzzleId]:
        return sorted(
            PuzzleId(int(year), int(day), int(part))
            for year, days in self._years.items()
            for day, parts in days.items()
            for part in parts
        )

    def solve_time(self, puzzle: PuzzleId) -> timedelta | None:
        """Time from unlocking to solving, if both were recorded."""
        record = self._record(puzzle)
        if not record or not record['unlocked_at'] or not record['solved_at']:
            return None
        return datetime.fromisoformat(record['solved_at']) - datetime.fromisoformat(record['unlocked_at'])

    def fill_answer(self, puzzle: PuzzleId, answer: str) -> bool:
        """Add an answer AoC already accepted. Returns whether anything changed."""
        known = self.answer(puzzle)
        if known == answer:
            return False
        if known is not None:
            raise StateError(f'{puzzle}: saved answer {known} differs from {answer} on AoC')

        record = self._record(puzzle) or self._add(puzzle)
        record['answer'] = answer
        self._save()
        return True

    def ensure(self, puzzle: PuzzleId) -> None:
        """Add an open record if there is none yet."""
        if self.is_known(puzzle):
            return
        self._add(puzzle)
        self._save()

    def record_attempt(self, puzzle: PuzzleId, value: object, result: Result) -> None:
        """Store AoC's verdict. Only call this with a real response from AoC."""
        result = Result(result)
        value = str(value).strip()
        if self.answer(puzzle) is not None:
            raise StateError(f'{puzzle} is already solved')

        record = self._record(puzzle) or self._add(puzzle)
        now = _now()
        record['attempts'].append({'value': value, 'result': result.value, 'at': now})
        if result is Result.CORRECT:
            record['answer'] = value
            record['solved_at'] = now
        self._save()

    def check_candidate(self, puzzle: PuzzleId, value: object) -> str | None:
        """Return the reason not to submit this value, or None if it may be submitted."""
        if self.answer(puzzle) is not None:
            return f'{puzzle} is already solved'

        value = str(value).strip()
        number = _as_int(value)
        for attempt in self.attempts(puzzle):
            if attempt['value'] == value:
                return f'{value} was already rejected ({attempt["result"]})'

            tried = _as_int(attempt['value'])
            if number is None or tried is None:
                continue
            if attempt['result'] == Result.TOO_LOW and number <= tried:
                return f'{value} is too low: {tried} was already too low'
            if attempt['result'] == Result.TOO_HIGH and number >= tried:
                return f'{value} is too high: {tried} was already too high'
        return None

    def _add(self, puzzle: PuzzleId) -> dict:
        record = {'answer': None, 'unlocked_at': _now(), 'solved_at': None, 'attempts': []}
        days = self._years.setdefault(str(puzzle.year), {})
        days.setdefault(str(puzzle.day), {})[str(puzzle.part)] = record
        return record

    def _save(self) -> None:
        years = {
            year: {
                day: dict(sorted(parts.items(), key=lambda item: int(item[0])))
                for day, parts in sorted(days.items(), key=lambda item: int(item[0]))
            }
            for year, days in sorted(self._years.items(), key=lambda item: int(item[0]))
        }
        text = json.dumps({'version': VERSION, 'years': years}, indent=2) + '\n'

        # Replacing the file in one go means an interrupted write can't corrupt it.
        temporary = self.path.with_name(self.path.name + '.tmp')
        temporary.write_text(text, encoding='utf-8')
        os.replace(temporary, self.path)
