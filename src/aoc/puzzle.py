from dataclasses import dataclass
from datetime import datetime, timedelta, timezone
from pathlib import Path

from aoc.errors import AocError

FIRST_YEAR = 2015

# The package is installed in editable mode, so this is the project folder.
PROJECT_ROOT = Path(__file__).resolve().parents[2]

# Puzzles unlock at midnight EST. There is no daylight saving time in December.
AOC_TIME = timezone(timedelta(hours=-5))


class PuzzleError(AocError, ValueError):
    pass


def last_day(year: int) -> int:
    """Events have 12 days from 2025 onward, 25 before that."""
    return 12 if year >= 2025 else 25


def unlock_time(year: int, day: int) -> datetime:
    return datetime(year, 12, day, tzinfo=AOC_TIME)


def is_unlocked(year: int, day: int, now: datetime | None = None) -> bool:
    return (now or datetime.now(AOC_TIME)) >= unlock_time(year, day)


def resolve_date(year: int | None, day: int | None, now: datetime | None = None) -> tuple[int, int]:
    """Fill in a missing year with the latest event and a missing day with today."""
    today = (now or datetime.now(AOC_TIME)).astimezone(AOC_TIME)

    if year is None:
        year = today.year if today.month == 12 else today.year - 1
    if day is None:
        if today.month != 12 or today.day > last_day(year):
            raise PuzzleError(f'There is no {year} puzzle for today: choose a day with -d')
        day = today.day

    PuzzleId(year, day, 1)  # validates both values
    return year, day


def day_folder(root: Path, year: int, day: int) -> Path:
    return root / 'challenges' / f'_{year}' / f'_{day}'


@dataclass(frozen=True, order=True)
class PuzzleId:
    year: int
    day: int
    part: int

    def __post_init__(self):
        if self.year < FIRST_YEAR:
            raise PuzzleError(f'Invalid year {self.year}: the first event was {FIRST_YEAR}')
        if not 1 <= self.day <= last_day(self.year):
            raise PuzzleError(f'Invalid day {self.day}: {self.year} has days 1 to {last_day(self.year)}')
        if self.part not in (1, 2):
            raise PuzzleError(f'Invalid part {self.part}: must be 1 or 2')

    def __str__(self):
        return f'{self.year} day {self.day} part {self.part}'
