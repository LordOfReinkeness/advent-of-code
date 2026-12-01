from datetime import datetime, timezone

import pytest

from aoc.puzzle import PuzzleError, is_unlocked, resolve_date


def utc(year, month, day, hour=12):
    return datetime(year, month, day, hour, tzinfo=timezone.utc)


@pytest.mark.parametrize('year, day, now, expected', [
    (None, None, utc(2026, 12, 3), (2026, 3)),
    (None, None, utc(2026, 12, 3, 4), (2026, 2)),   # still the 2nd in AoC time
    (None, 5, utc(2027, 1, 10), (2026, 5)),         # latest event
    (2024, None, utc(2026, 12, 20), (2024, 20)),
    (2024, 25, utc(2026, 6, 1), (2024, 25)),
])
def test_resolve_date(year, day, now, expected):
    assert resolve_date(year, day, now) == expected


@pytest.mark.parametrize('year, day, now', [
    (None, None, utc(2026, 12, 13)),    # the event has 12 days
    (None, None, utc(2026, 6, 1)),
    (2026, 13, utc(2026, 12, 1)),
])
def test_invalid_dates(year, day, now):
    with pytest.raises(PuzzleError):
        resolve_date(year, day, now)


def test_unlocks_at_midnight_est():
    assert not is_unlocked(2026, 1, utc(2026, 12, 1, 4))
    assert is_unlocked(2026, 1, utc(2026, 12, 1, 5))
