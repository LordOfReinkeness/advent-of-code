import time
import tracemalloc

import pytest

from aoc.stats import measure


def test_returns_the_value_and_plausible_numbers():
    value, usage = measure(sum, range(1_000_000))

    assert value == 499999500000
    assert usage.wall > 0
    assert usage.cpu > 0
    assert 1024 ** 2 < usage.peak_rss < 1024 ** 4
    assert usage.rss_growth >= 0
    assert usage.peak_heap is None
    assert usage.profile is None


def test_sleeping_needs_wall_time_but_little_cpu():
    _, usage = measure(time.sleep, 0.1)

    assert usage.wall >= 0.1
    assert usage.cpu < 0.05


def test_heap_peak_counts_temporary_objects():
    _, usage = measure(lambda: len(bytearray(20 * 1024 ** 2)), memory=True)

    assert 20 * 1024 ** 2 <= usage.peak_heap < 25 * 1024 ** 2
    assert not tracemalloc.is_tracing()


def test_tracing_stops_after_an_error():
    with pytest.raises(ZeroDivisionError):
        measure(lambda: 1 / 0, memory=True)
    assert not tracemalloc.is_tracing()


def test_profile_names_the_functions():
    def slow_helper():
        return sum(range(1000))

    _, usage = measure(lambda: slow_helper(), profile=True)
    assert 'slow_helper' in usage.profile


def test_text():
    _, usage = measure(time.sleep, 0.01)
    text = str(usage)

    for part in ('wall', 'CPU', 'user', 'sys', '%', 'peak RSS'):
        assert part in text
    assert 'peak heap' not in text
