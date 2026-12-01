"""Loads and executes solutions."""
import importlib.util
import sys
from dataclasses import dataclass
from pathlib import Path

from aoc._debug import debug
from aoc.errors import AocError
from aoc.puzzle import PuzzleId, day_folder
from aoc.stats import Usage, measure


class RunnerError(AocError):
    pass


@dataclass(frozen=True)
class Run:
    value: object
    usage: Usage
    parse_usage: Usage | None = None    # only for solutions with solve(parsed)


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

    if hasattr(module, 'solve'):
        if not hasattr(module, 'parse_input'):
            raise RunnerError(f'{path} has solve(data) but does not import parse_input')
    elif not hasattr(module, 'main'):
        raise RunnerError(f'{path} has no solve(data) or main(data) function')
    return module


def run(root: Path, puzzle: PuzzleId, data: str, *,
        debugging: bool = False, memory: bool = False, profile: bool = False) -> Run:
    """Run solve(parsed data), or main(raw data) for older solutions."""
    # Set before loading, so that code at module level sees it too.
    debug.enabled = debugging
    try:
        module = load_solution(root, puzzle)
        if hasattr(module, 'solve'):
            function = module.solve
            data, parse_usage = measure(module.parse_input, data)
        else:
            function, parse_usage = module.main, None
        value, usage = measure(function, data, memory=memory, profile=profile)
    finally:
        debug.enabled = False
    return Run(value, usage, parse_usage)
