"""Measures the time and memory a function call needs."""
import cProfile
import io
import pstats
import resource
import sys
import time
import tracemalloc
from dataclasses import dataclass

from aoc.style import paint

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

    def columns(self) -> dict[str, str]:
        return {
            'wall': format_time(self.wall),
            'CPU': format_time(self.cpu),
            'user': format_time(self.user),
            'sys': format_time(self.system),
            # Meaningless for shorter runs.
            'CPU%': f'{self.cpu / self.wall:.0%}' if self.wall >= 0.001 else '-',
            'peak RSS': format_size(self.peak_rss),
            'growth': f'+{format_size(self.rss_growth)}',
            'peak heap': format_size(self.peak_heap) if self.peak_heap is not None else '-',
        }


def usage_table(rows: dict[str, Usage]) -> str:
    """One line per usage, under a line with the column names."""
    names = list(next(iter(rows.values())).columns())
    if all(usage.peak_heap is None for usage in rows.values()):
        names.remove('peak heap')

    lines = [paint(_table_line('', names), 'dim')]
    for label, usage in rows.items():
        columns = usage.columns()
        wall, *rest = (columns[name] for name in names)
        lines.append(_table_line(label, [wall]) + paint(_cells(rest), 'dim'))
    return '\n'.join(lines)


def _table_line(label: str, cells: list[str]) -> str:
    return f'  {label:<6}{_cells(cells)}'


def _cells(cells: list[str]) -> str:
    return ''.join(f' {cell:>10}' for cell in cells)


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
