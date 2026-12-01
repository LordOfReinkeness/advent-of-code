"""Loads and executes solutions."""
import importlib.util
import sys
import time
from dataclasses import dataclass
from pathlib import Path

from aoc.errors import AocError
from aoc.puzzle import PuzzleId, day_folder


class RunnerError(AocError):
    pass


@dataclass(frozen=True)
class Run:
    value: object
    seconds: float


def load_solution(root: Path, puzzle: PuzzleId):
    path = day_folder(root, puzzle.year, puzzle.day) / f'part_{puzzle.part}.py'
    if not path.exists():
        raise RunnerError(f'There is no solution for {puzzle}: create it with "aoc init"')

    # Solutions import challenges._<year>._<day>.input_parse.
    if str(root) not in sys.path:
        sys.path.append(str(root))

    name = f'aoc_solution_{puzzle.year}_{puzzle.day}_{puzzle.part}'
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)

    if not hasattr(module, 'main'):
        raise RunnerError(f'{path} has no main(data) function')
    return module


def run(root: Path, puzzle: PuzzleId, data: str) -> Run:
    module = load_solution(root, puzzle)
    start = time.perf_counter()
    value = module.main(data)
    return Run(value, time.perf_counter() - start)
