"""Command line interface. The only module that prints results or sets exit codes."""
import argparse
import json
import os
import sys
import time
from pathlib import Path

from aoc import bench, guard, runner, scaffold
from aoc.errors import AocError
from aoc.puzzle import PROJECT_ROOT, PuzzleId, day_folder, is_unlocked, resolve_date, unlock_time
from aoc.state import Result, State, StateError
from aoc.stats import format_size, format_time

VERDICTS = {
    'correct': "That's the right answer!",
    'too_low': "That's not the right answer: too low.",
    'too_high': "That's not the right answer: too high.",
    'wrong': "That's not the right answer.",
}


class CliError(AocError):
    pass


def make_client(root: Path):
    # Imported here so that commands without network access start faster.
    from dotenv import load_dotenv

    from aoc.client import Client

    load_dotenv(root / '.env')
    return Client(os.getenv('SESSION_COOKIE'))


class App:
    def __init__(self, root: Path = PROJECT_ROOT, client_factory=make_client):
        self.root = root
        self._client_factory = client_factory
        self._client = None
        self.state = State.load(root / 'state.json')
        self.cooldown = guard.Cooldown(root / '.aoc' / 'cooldown.json')

    @property
    def client(self):
        if self._client is None:
            self._client = self._client_factory(self.root)
        return self._client

    def init(self, args) -> int:
        year, day = resolve_date(args.year, args.day)
        self._check_unlocked(year, day)

        created = scaffold.create_day(self.root, year, day, lambda: self.client,
                                      part_2_unlocked=self.state.is_known(PuzzleId(year, day, 2)))
        self.state.ensure(PuzzleId(year, day, 1))
        if (day_folder(self.root, year, day) / 'Puzzle_2.md').exists():
            self.state.ensure(PuzzleId(year, day, 2))

        for path in created:
            print(f'Created {path.relative_to(self.root)}')
        if not created:
            print('Nothing to do: all files already exist')
        return 0

    def run(self, args) -> int:
        year, day = resolve_date(args.year, args.day)
        failed = False
        for puzzle in self._parts_to_run(year, day, args.part):
            result =self._execute(puzzle, test=args.test, debugging=args.debug,
                                   memory=args.memory, profile=args.profile)
            if args.test:
                failed |= not self._check_example(puzzle, result.value)
                continue
            answer = self.state.answer(puzzle)
            if answer is None:
                continue
            if str(result.value) == answer:
                print('Matches the saved answer')
            else:
                print(f'WARNING: differs from the saved answer {answer}')
        return 1 if failed else 0

    def submit(self, args) -> int:
        year, day = resolve_date(args.year, args.day)
        open_parts = [p for p in self._both_parts(year, day) if self.state.answer(p) is None]
        if args.part:
            puzzle = PuzzleId(year, day, args.part)
        elif open_parts:
            puzzle = open_parts[0]
        else:
            raise CliError(f'{year} day {day} is already solved')
        if self.state.answer(puzzle) is not None:
            raise CliError(f'{puzzle} is already solved')

        remaining = self.cooldown.remaining(puzzle)
        if remaining:
            raise CliError(f'Too early: AoC accepts the next attempt in {remaining}')

        value = self._execute(puzzle).value
        reason = guard.refuse_value(puzzle, value)
        if reason:
            raise CliError(f'Not submitted: {reason}')

        value = str(value).strip()
        reason = self.state.check_candidate(puzzle, value)
        if reason and not args.force:
            raise CliError(f'Not submitted: {reason}. Use --force to submit anyway')

        print(f'Submitting {value}')
        reply = self.client.submit(year, day, puzzle.part, value)
        return self._handle_reply(puzzle, value, reply)

    def status(self, args) -> int:
        puzzles = [p for p in self.state.puzzles() if args.year in (None, p.year)]
        if not puzzles:
            print('No puzzles found')
            return 0

        for year in sorted({p.year for p in puzzles}):
            days = sorted({p.day for p in puzzles if p.year == year})
            solved = sum(self.state.answer(p) is not None for p in puzzles if p.year == year)
            print(f'{year}: {solved} parts solved')
            print(f'  {"Day":>3}  {"Part 1":<24}{"Part 2":<24}')
            for day in days:
                cells = ''.join(f'{self._status_text(p):<24}' for p in self._both_parts(year, day))
                print(f'  {day:>3}  {cells}'.rstrip())
        return 0

    def sync(self, args) -> int:
        year = args.year or resolve_date(None, 1)[0]
        days = sorted({p.day for p in self.state.puzzles() if p.year == year})
        if args.day:
            days = [args.day]
        elif not args.all:
            days = [d for d in days
                    if any(self.state.answer(p) is None for p in self._both_parts(year, d))]

        conflicts = 0
        for index, day in enumerate(days):
            if index:
                time.sleep(1)  # be polite to AoC
            page = self.client.puzzle_page(year, day)
            if not page.logged_in:
                raise CliError('AoC did not accept the session cookie: update SESSION_COOKIE in .env')
            for part in range(1, min(len(page.parts), 2) + 1):
                self.state.ensure(PuzzleId(year, day, part))
            for part, answer in enumerate(page.answers, start=1):
                puzzle = PuzzleId(year, day, part)
                try:
                    if self.state.fill_answer(puzzle, answer):
                        print(f'{puzzle}: added {answer}')
                except StateError as error:
                    conflicts += 1
                    print(f'CONFLICT {error}')
        print(f'Checked {len(days)} days of {year}')
        return 1 if conflicts else 0

    def bench(self, args) -> int:
        year = resolve_date(args.year, args.day or 1)[0]
        puzzles = [p for p in self.state.puzzles()
                   if p.year == year and args.part in (None, p.part)]
        if args.day:
            puzzles = [p for p in puzzles if p.day == args.day]
        else:
            puzzles = [p for p in puzzles if self.state.answer(p) is not None]
        if not puzzles:
            raise CliError('There is nothing to measure')

        print(f'{year}, {args.repetitions} runs per part, times include parsing')
        print(f'{"Day":>3} {"Part":>4} {"Min":>11} {"Median":>11} {"Parse":>11} {"CPU":>11} '
              f'{"Peak RSS":>10}  Result')
        failed = False
        total = 0.0
        for puzzle in puzzles:
            result = bench.benchmark(self.root, puzzle, args.repetitions, args.timeout)
            start = f'{puzzle.day:>3} {puzzle.part:>4}'
            if result.status != 'ok':
                failed = True
                details = f': {result.error}' if result.error else ''
                print(f'{start} {result.status}{details}', flush=True)
                continue

            answer = self.state.answer(puzzle)
            if answer is None:
                verdict = 'open'
            elif result.value == answer:
                verdict = 'match'
            else:
                verdict = f'DIFFERS: {result.value}'
                failed = True
            total += result.median
            parse = format_time(result.parse) if result.parse is not None else '-'
            print(f'{start} {format_time(result.minimum):>11} {format_time(result.median):>11} '
                  f'{parse:>11} {format_time(result.cpu):>11} {format_size(result.peak_rss):>10}  {verdict}',
                  flush=True)
        print(f'Sum of medians: {format_time(total)}')
        return 1 if failed else 0

    def _execute(self, puzzle: PuzzleId, test: bool = False, debugging: bool = False,
                 memory: bool = False, profile: bool = False) -> runner.Run:
        data = self._read_data(puzzle, test)
        result = runner.run(self.root, puzzle, data,
                            debugging=debugging, memory=memory, profile=profile)
        print(f'Part {puzzle.part}: {result.value}')
        if result.parse_usage:
            print(f'Parse: {result.parse_usage}')
            print(f'Solve: {result.usage}')
        else:
            print(result.usage)
        options = [name for name, used in
                   [('--debug', debugging), ('--memory', memory), ('--profile', profile)] if used]
        if options:
            print(f'Note: {" and ".join(options)} distorts these numbers')
        if result.usage.profile:
            print(f'\n{result.usage.profile}\n')
        return result

    def _read_data(self, puzzle: PuzzleId, test: bool) -> str:
        folder = day_folder(self.root, puzzle.year, puzzle.day)
        if not folder.exists():
            raise CliError(f'{puzzle.year} day {puzzle.day} does not exist: create it with "aoc init"')
        if test:
            path = folder / 'testdata.txt'
            # Some puzzles have a different example for part 2.
            if puzzle.part == 2 and (folder / 'testdata_2.txt').exists():
                path = folder / 'testdata_2.txt'
            name = path.relative_to(self.root)
            if scaffold.write_new(path, ''):
                raise CliError(f'{name} was missing, so an empty one was created: paste the example there')
            data = path.read_text(encoding='utf-8')
            if not data.strip():
                raise CliError(f'{name} is empty: paste the example there')
            print(f'Example: {name}')
            return data

        path = folder / 'input.txt'
        if not path.exists():
            self._check_unlocked(puzzle.year, puzzle.day)
            scaffold.write_new(path, self.client.input(puzzle.year, puzzle.day))
            print(f'Downloaded {path.relative_to(self.root)}')
        return path.read_text(encoding='utf-8')

    def _check_example(self, puzzle: PuzzleId, value: object) -> bool:
        """Print PASS or FAIL if the expected result is known. Returns False on FAIL."""
        path = day_folder(self.root, puzzle.year, puzzle.day) / 'expected.json'
        if not path.exists():
            return True
        try:
            expected = json.loads(path.read_text(encoding='utf-8')).get(str(puzzle.part))
        except (ValueError, AttributeError) as error:
            raise CliError(f'{path.relative_to(self.root)} is not a valid JSON object') from error

        if expected is None:
            print(f'No expected result: add it to {path.relative_to(self.root)}')
            return True
        if str(value) == str(expected):
            print('PASS')
            return True
        print(f'FAIL: expected {expected}')
        return False

    def _handle_reply(self, puzzle: PuzzleId, value: str, reply) -> int:
        kind = reply.kind.value
        if reply.wait:
            self.cooldown.start(puzzle, reply.wait)
        if kind in VERDICTS:
            # Save first, so that nothing afterwards can lose the verdict.
            self.state.record_attempt(puzzle, value, Result(kind))
            print(VERDICTS[kind])
            if reply.wait:
                print(f'Wait {reply.wait} before the next attempt')
            if kind == 'correct' and puzzle.part == 1:
                self._fetch_part_2(puzzle.year, puzzle.day)
            return 0 if kind == 'correct' else 1

        if kind == 'cooldown':
            print(f'Too early: wait {reply.wait or "a little"} before the next attempt')
        elif kind == 'wrong_level':
            print('AoC does not expect an answer for this part. It may already be solved: try "aoc sync"')
        else:
            path = self.root / '.aoc' / 'last-error.md'
            path.parent.mkdir(exist_ok=True)
            path.write_text(reply.text + '\n', encoding='utf-8')
            print(f'AoC sent an unexpected reply, saved to {path.relative_to(self.root)}:')
            print(reply.text[:500])
        return 1

    def _fetch_part_2(self, year: int, day: int) -> None:
        parts = self.client.puzzle_page(year, day).parts
        if len(parts) < 2:
            print('AoC does not show part 2 yet')
            return
        path = day_folder(self.root, year, day) / 'Puzzle_2.md'
        scaffold.write_new(path, parts[1])
        self.state.ensure(PuzzleId(year, day, 2))
        print(f'Part 2 is in {path.relative_to(self.root)}')

    def _parts_to_run(self, year: int, day: int, part: int | None) -> list[PuzzleId]:
        """The chosen part, else the first unsolved one, else both."""
        if part:
            return [PuzzleId(year, day, part)]
        both = self._both_parts(year, day)
        return [p for p in both if self.state.answer(p) is None][:1] or both

    def _status_text(self, puzzle: PuzzleId) -> str:
        if not self.state.is_known(puzzle):
            return '-'
        attempts = len(self.state.attempts(puzzle))
        details = [f'{attempts} tries'] if attempts else []
        solve_time = self.state.solve_time(puzzle)
        if solve_time is not None:
            details.append(str(solve_time))
        text = 'solved' if self.state.answer(puzzle) is not None else 'open'
        return f'{text} ({", ".join(details)})' if details else text

    @staticmethod
    def _both_parts(year: int, day: int) -> list[PuzzleId]:
        return [PuzzleId(year, day, 1), PuzzleId(year, day, 2)]

    @staticmethod
    def _check_unlocked(year: int, day: int) -> None:
        if not is_unlocked(year, day):
            local = unlock_time(year, day).astimezone()
            raise CliError(f'{year} day {day} unlocks on {local:%Y-%m-%d at %H:%M} your time')


def _positive(convert):
    def parse(text: str):
        number = convert(text)
        if not number > 0:
            raise argparse.ArgumentTypeError('must be greater than 0')
        return number
    return parse


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog='aoc', description='Advent of Code framework')
    commands = parser.add_subparsers(dest='command', required=True)

    date = argparse.ArgumentParser(add_help=False)
    date.add_argument('-d', '--day', type=int, help='default: today in AoC time')
    date.add_argument('-y', '--year', type=int, help='default: the latest event')

    part = argparse.ArgumentParser(add_help=False)
    part.add_argument('-p', '--part', type=int, choices=(1, 2), help='default: first unsolved part')

    commands.add_parser('init', parents=[date], help='set up a day')

    run = commands.add_parser('run', parents=[date, part], help='run a solution')
    run.add_argument('-t', '--test', action='store_true', help='use testdata.txt')
    run.add_argument('-D', '--debug', action='store_true', help='switch on "from aoc import debug"')
    measuring = run.add_mutually_exclusive_group()
    measuring.add_argument('--memory', action='store_true', help='also measure the peak Python heap')
    measuring.add_argument('--profile', action='store_true', help='also show the slowest functions')

    submit = commands.add_parser('submit', parents=[date, part], help='run on real input and submit')
    submit.add_argument('--force', action='store_true', help='submit although the value was refused')

    benchmark = commands.add_parser('bench', help='measure solutions repeatedly')
    benchmark.add_argument('-d', '--day', type=int, help='default: all solved parts of the year')
    benchmark.add_argument('-y', '--year', type=int, help='default: the latest event')
    benchmark.add_argument('-p', '--part', type=int, choices=(1, 2), help='default: both parts')
    benchmark.add_argument('-n', '--repetitions', type=_positive(int), default=5, help='default: 5')
    benchmark.add_argument('--timeout', type=_positive(float), default=60,
                           help='seconds per run, default: 60')

    status = commands.add_parser('status', help='show progress')
    status.add_argument('-y', '--year', type=int, help='default: all years')

    sync = commands.add_parser('sync', parents=[date], help='fill in answers AoC already accepted')
    sync.add_argument('--all', action='store_true', help='also check days that are already solved')
    return parser


def main(argv: list[str] | None = None, app: App | None = None) -> int:
    args = build_parser().parse_args(argv)
    try:
        app = app or App()
        return getattr(app, args.command)(args)
    except AocError as error:
        print(f'Error: {error}', file=sys.stderr)
        return 1
