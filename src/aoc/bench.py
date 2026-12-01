"""Measures solutions repeatedly, each time in a fresh process."""
import json
import os
import signal
import statistics
import subprocess
import sys
import tempfile
from dataclasses import dataclass, field
from pathlib import Path

from aoc import runner
from aoc.puzzle import PuzzleId, day_folder


@dataclass
class Benchmark:
    puzzle: PuzzleId
    status: str = 'ok'      # ok, no input, timeout or error
    error: str = ''
    value: str | None = None
    walls: list[float] = field(default_factory=list)    # parsing and solving, in seconds
    parses: list[float] = field(default_factory=list)   # only for solve(parsed)
    cpus: list[float] = field(default_factory=list)
    peak_rss: int = 0

    @property
    def minimum(self) -> float:
        return min(self.walls)

    @property
    def median(self) -> float:
        return statistics.median(self.walls)

    @property
    def parse(self) -> float | None:
        return statistics.median(self.parses) if self.parses else None

    @property
    def cpu(self) -> float:
        return statistics.median(self.cpus)


def benchmark(root: Path, puzzle: PuzzleId, repetitions: int, timeout: float) -> Benchmark:
    result = Benchmark(puzzle)
    if not (day_folder(root, puzzle.year, puzzle.day) / 'input.txt').exists():
        result.status = 'no input'
        return result

    for _ in range(repetitions):
        status, outcome = _run_process(root, puzzle, timeout)
        if status != 'ok':
            result.status, result.error = status, outcome
            break
        result.value = outcome['value']
        result.walls.append(outcome['wall'])
        result.cpus.append(outcome['cpu'])
        result.peak_rss = max(result.peak_rss, outcome['peak_rss'])
        if outcome['parse'] is not None:
            result.parses.append(outcome['parse'])
    return result


def _run_process(root: Path, puzzle: PuzzleId, timeout: float):
    with tempfile.TemporaryDirectory() as folder:
        output = Path(folder) / 'result.json'
        log = Path(folder) / 'log.txt'
        command = [sys.executable, '-P', '-m', 'aoc.bench', str(root),
                   str(puzzle.year), str(puzzle.day), str(puzzle.part), str(output)]
        # Agg keeps matplotlib from opening windows.
        environment = {**os.environ, 'MPLBACKEND': 'Agg'}
        with open(log, 'wb') as log_file:
            process = subprocess.Popen(command, stdin=subprocess.DEVNULL, stdout=log_file,
                                       stderr=subprocess.STDOUT, env=environment, cwd=root,
                                       start_new_session=True)
            try:
                process.wait(timeout)
            except subprocess.TimeoutExpired:
                return 'timeout', f'over {timeout:g} s'
            finally:
                # Also covers Ctrl-C: the solution must not keep running.
                if process.poll() is None:
                    os.killpg(process.pid, signal.SIGKILL)
                    process.wait()

        if process.returncode != 0 or not output.exists():
            lines = log.read_text(errors='replace').strip().splitlines()
            return 'error', lines[-1] if lines else f'exit code {process.returncode}'
        return 'ok', json.loads(output.read_text())


def _worker(root: str, year: str, day: str, part: str, output: str) -> None:
    puzzle = PuzzleId(int(year), int(day), int(part))
    data = (day_folder(Path(root), puzzle.year, puzzle.day) / 'input.txt').read_text(encoding='utf-8')
    result = runner.run(Path(root), puzzle, data)

    usage, parse = result.usage, result.parse_usage
    Path(output).write_text(json.dumps({
        'value': str(result.value),
        'wall': usage.wall + (parse.wall if parse else 0),
        'parse': parse.wall if parse else None,
        'cpu': usage.cpu + (parse.cpu if parse else 0),
        'peak_rss': usage.peak_rss,
    }))


if __name__ == '__main__':
    _worker(*sys.argv[1:])
