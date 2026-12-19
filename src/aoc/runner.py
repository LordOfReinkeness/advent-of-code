"""Loads and executes solutions."""
import importlib
import importlib.machinery
import importlib.util
import sys
from collections.abc import Callable
from dataclasses import dataclass
from pathlib import Path

from aoc._debug import debug
from aoc._testdata import testdata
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


@dataclass(frozen=True)
class Solution:
    function: Callable
    parse: Callable | None    # None for main(raw data)


def load_solution(root: Path, puzzle: PuzzleId) -> Solution:
    folder = day_folder(root, puzzle.year, puzzle.day)
    path = folder / f'part_{puzzle.part}.py'
    if not path.exists():
        raise RunnerError(f'There is no solution for {puzzle}: create it with "aoc init"')

    # Older solutions import from challenges._<year>._<day> and other days.
    if str(root) not in sys.path:
        sys.path.append(str(root))

    package = load_day_package(root, folder)
    module = load_module(f'{package}.part_{puzzle.part}', path)

    if hasattr(module, 'solve'):
        return Solution(module.solve, find_parse_input(module, package, folder))
    if hasattr(module, 'main'):
        return Solution(module.main, None)
    raise RunnerError(f'{path} has no solve(data) or main(data) function')


def load_day_package(root: Path, folder: Path) -> str:
    """Make the day folder a package, so that solutions can use "from .shared import ...".

    It is created anew for every run: an edited shared.py is read again, and
    module level code sees the current debug and testdata flags.
    """
    name = '.'.join(folder.relative_to(root).parts)
    for key in [key for key in sys.modules if key == name or key.startswith(name + '.')]:
        del sys.modules[key]
    importlib.invalidate_caches()    # finds files created a moment ago

    spec = importlib.machinery.ModuleSpec(name, None, is_package=True)
    spec.submodule_search_locations = [str(folder)]
    sys.modules[name] = importlib.util.module_from_spec(spec)
    return name


def load_module(name: str, path: Path):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


def find_parse_input(module, package: str, folder: Path) -> Callable:
    """parse_input from input_parse.py, or from the solution itself as in older solutions."""
    if hasattr(module, 'parse_input'):
        return module.parse_input
    path = folder / 'input_parse.py'
    if path.exists():
        parse = getattr(importlib.import_module(f'{package}.input_parse'), 'parse_input', None)
        if parse is not None:
            return parse
    raise RunnerError(f'{module.__file__} has solve(data), but {path} has no parse_input(data)')


def run(root: Path, puzzle: PuzzleId, data: str, *, test: bool = False,
        debugging: bool = False, memory: bool = False, profile: bool = False) -> Run:
    """Run solve(parsed data), or main(raw data) for older solutions."""
    # Set before loading, so that code at module level sees them too.
    debug.enabled = debugging
    testdata.enabled = test
    try:
        solution = load_solution(root, puzzle)
        parse_usage = None
        if solution.parse is not None:
            data, parse_usage = measure(solution.parse, data)
        value, usage = measure(solution.function, data, memory=memory, profile=profile)
    finally:
        debug.enabled = False
        testdata.enabled = False
    return Run(value, usage, parse_usage)
