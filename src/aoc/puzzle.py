from dataclasses import dataclass

FIRST_YEAR = 2015


def last_day(year: int) -> int:
    """Events have 12 days from 2025 onward, 25 before that."""
    return 12 if year >= 2025 else 25


@dataclass(frozen=True, order=True)
class PuzzleId:
    year: int
    day: int
    part: int

    def __post_init__(self):
        if self.year < FIRST_YEAR:
            raise ValueError(f'Invalid year {self.year}: the first event was {FIRST_YEAR}')
        if not 1 <= self.day <= last_day(self.year):
            raise ValueError(f'Invalid day {self.day}: {self.year} has days 1 to {last_day(self.year)}')
        if self.part not in (1, 2):
            raise ValueError(f'Invalid part {self.part}: must be 1 or 2')

    def __str__(self):
        return f'{self.year} day {self.day} part {self.part}'
