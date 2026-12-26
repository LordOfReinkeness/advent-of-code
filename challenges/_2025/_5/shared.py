"""Code for both parts. Import it in a part with: from .shared import ..."""
from __future__ import annotations


class IdRange:
    def __init__(self, start: int, end: int):
        self.start = start
        self.end = end

    def __lt__(self, other: IdRange):
        return self.start < other.start

    def __str__(self):
        return f'Range from {self.start} to {self.end}'

    def join(self, other):
        assert self.start <= other.start

        if self.end >= other.start:
            self.end = max(self.end, other.end)
        else:
            raise IdRangeJoinException

    def contains(self, ingredient):
        return self.start <= ingredient <= self.end

    def get_range(self):
        return range(self.start, self.end + 1)


class IdRangeJoinException(Exception):
    pass
