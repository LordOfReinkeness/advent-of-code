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


def join_id_ranges(ranges):
    non_spoiled_ranges = [IdRange(id_range[0], id_range[1]) for id_range in ranges]
    non_spoiled_ranges.sort()

    joined_non_spoiled_ranges = []

    while len(non_spoiled_ranges) > 1:
        first_range = non_spoiled_ranges.pop(0)
        second_range = non_spoiled_ranges.pop(0)

        try:
            first_range.join(second_range)
        except IdRangeJoinException:
            joined_non_spoiled_ranges.append(first_range)
            non_spoiled_ranges.insert(0, second_range)
        else:
            non_spoiled_ranges.insert(0, first_range)

    joined_non_spoiled_ranges += non_spoiled_ranges
    return joined_non_spoiled_ranges
