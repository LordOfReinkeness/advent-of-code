"""Measures the time and memory a function call needs."""
import cProfile
import io
import pstats
import resource
import sys
import time
import tracemalloc
from dataclasses import dataclass

# ru_maxrss is in bytes on macOS and in kilobytes on Linux.
RSS_UNIT = 1 if sys.platform == 'darwin' else 1024
PROFILE_LINES = 15


@dataclass(frozen=True)
class Usage:
    wall: float                     # seconds
    user: float                     # seconds of CPU time in Python and libraries
    system: float                   # seconds of CPU time in the operating system
    peak_rss: int                   # highest memory of the process so far, in bytes
    rss_growth: int                 # how much the call raised that peak
    peak_heap: int | None = None    # highest Python heap, only with memory=True
    profile: str | None = None      # slowest functions, only with profile=True

    @property
    def cpu(self) -> float:
        return self.user + self.system

    def __str__(self):
        text = (f'wall {format_time(self.wall)} | CPU {format_time(self.cpu)} '
                f'(user {format_time(self.user)}, sys {format_time(self.system)})')
        if self.wall >= 0.001:  # meaningless for shorter runs
            text += f' | {self.cpu / self.wall:.0%}'
        text += f' | peak RSS {format_size(self.peak_rss)} (+{format_size(self.rss_growth)})'
        if self.peak_heap is not None:
            text += f' | peak heap {format_size(self.peak_heap)}'
        return text


def measure(function, *args, memory: bool = False, profile: bool = False) -> tuple[object, Usage]:
    """Call the function. Memory and profile slow the call down and distort its times."""
    profiler = cProfile.Profile() if profile else None
    peak_heap = None

    if memory:
        tracemalloc.start()
    try:
        before = resource.getrusage(resource.RUSAGE_SELF)
        start = time.perf_counter()
        if profiler:
            value = profiler.runcall(function, *args)
        else:
            value = function(*args)
        wall = time.perf_counter() - start
        after = resource.getrusage(resource.RUSAGE_SELF)
        if memory:
            peak_heap = tracemalloc.get_traced_memory()[1]
    finally:
        if memory:
            tracemalloc.stop()

    return value, Usage(
        wall=wall,
        user=after.ru_utime - before.ru_utime,
        system=after.ru_stime - before.ru_stime,
        peak_rss=after.ru_maxrss * RSS_UNIT,
        rss_growth=(after.ru_maxrss - before.ru_maxrss) * RSS_UNIT,
        peak_heap=peak_heap,
        profile=_report(profiler) if profiler else None,
    )


def _report(profiler: cProfile.Profile) -> str:
    output = io.StringIO()
    pstats.Stats(profiler, stream=output).strip_dirs().sort_stats('cumulative').print_stats(PROFILE_LINES)
    return output.getvalue().strip()


def format_time(seconds: float) -> str:
    return f'{seconds:.2f} s' if seconds >= 1 else f'{seconds * 1000:.2f} ms'


def format_size(size: int) -> str:
    return f'{size / 1024 ** 2:.1f} MB'
