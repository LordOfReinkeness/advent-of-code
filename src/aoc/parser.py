"""Command line options and help texts."""
import argparse
import re
from collections.abc import Callable
from dataclasses import dataclass
from textwrap import indent

TODAY = 'default: today in AoC time (unlocks at midnight EST)'
LATEST = 'default: the latest event'

# challenges/_<year>/_<day>, optionally with a file such as part_2.py
DAY_PATH = re.compile(r'(?:^|/)challenges/_(\d+)/_(\d+)(?:/(?:part_([12])\.py$)?.*)?$')


@dataclass(frozen=True)
class Command:
    name: str
    summary: str        # for the list of commands
    description: str    # for the help of the command
    add_options: Callable[[argparse.ArgumentParser], None]
    examples: str = ''


def _add_puzzle(parser, *, year=LATEST, day: str | None = None, part: str | None = None, file: bool = False):
    """Add the options that choose a puzzle, each with its own default text."""
    group = parser.add_argument_group('puzzle')
    group.add_argument('-y', '--year', type=int, help=year)
    if day:
        group.add_argument('-d', '--day', type=int, help=day)
    if part:
        group.add_argument('-p', '--part', type=int, choices=(1, 2), help=part)
    if file:
        group.add_argument('-f', '--file', metavar='PATH',
                           help='take the puzzle from a file of it, such as challenges/_2026/_7/part_1.py: '
                                'year and day, and the part from part_1.py or part_2.py. '
                                'The other options win; ignored for other files')


def apply_file(args) -> None:
    """Fill in year, day and part from --file where they weren't given."""
    found = DAY_PATH.search((getattr(args, 'file', None) or '').replace('\\', '/'))
    if not found:
        return
    for name, value in zip(('year', 'day', 'part'), found.groups()):
        if value is not None and getattr(args, name, 0) is None:
            setattr(args, name, int(value))


def _init(parser):
    _add_puzzle(parser, day=TODAY, file=True)


def _run(parser):
    _add_puzzle(parser, day=TODAY, part='default: first unsolved part, or both if solved', file=True)

    group = parser.add_argument_group('input')
    group.add_argument('-t', '--test', action='store_true',
                       help='use testdata.txt and check expected.json')

    group = parser.add_argument_group('debugging (distorts the stats)')
    group.add_argument('-D', '--debug', action='store_true', help='switch on "from aoc import debug"')

    group = parser.add_argument_group('measuring (distorts the normal stats)')
    group = group.add_mutually_exclusive_group()
    group.add_argument('--memory', action='store_true', help='also measure the peak Python heap')
    group.add_argument('--profile', action='store_true',
                       help='also show the slowest functions (not with --memory)')


def _submit(parser):
    _add_puzzle(parser, day=TODAY, part='default: first unsolved part', file=True)

    group = parser.add_argument_group('submission')
    group.add_argument('--force', action='store_true',
                       help='submit values known to be rejected, too low or too high')


def _status(parser):
    _add_puzzle(parser, year='default: all years')


def _sync(parser):
    _add_puzzle(parser, day='default: all known days that are not fully solved')

    group = parser.add_argument_group('selection')
    group.add_argument('--all', action='store_true', help='also check fully solved days')


def _bench(parser):
    _add_puzzle(parser, day='default: all solved parts of the year', part='default: both parts', file=True)

    group = parser.add_argument_group('measuring')
    group.add_argument('-n', '--repetitions', type=_positive(int), default=5, metavar='N',
                       help='runs per part, default: 5')
    group.add_argument('--timeout', type=_positive(float), default=60, metavar='SECONDS',
                       help='limit per run, default: 60')


GROUPS = {
    'solving': [
        Command('init', "create today's files, or whatever is missing",
                'Create the files of a day, or whatever is missing. Never overwrites a file.',
                _init),
        Command('run', 'run a solution and show its stats',
                'Run a solution, show its stats and compare it with the saved answer.',
                _run,
                'aoc run --test -p 2       part 2 on the example\n'
                'aoc run -y 2024 -d 18     an older puzzle\n'
                'aoc run -f challenges/_2026/_7/part_1.py\n'
                '                          the puzzle of a file, as editors pass it'),
        Command('submit', 'run on real input and submit the answer',
                'Run a solution on real input and submit the answer, always with debug off.',
                _submit),
    ],
    'overview': [
        Command('status', 'show solved and open parts',
                'Show solved and open parts, with attempts and the time from unlocking to solving.',
                _status),
        Command('sync', 'fill in answers AoC already accepted',
                'Read accepted answers from the puzzle pages and fill gaps. Never overwrites an answer.',
                _sync),
        Command('bench', 'measure solved parts repeatedly',
                'Measure solutions repeatedly, each run in a fresh process with debug off.',
                _bench,
                'aoc bench -y 2025         all solved parts of a year\n'
                'aoc bench -d 5 -n 20      one day, 20 runs per part'),
    ],
}

TYPICAL_DAY = '''aoc init
aoc run --test
aoc run
aoc submit'''


def _overview() -> str:
    sections = [
        f'{title}:\n' + '\n'.join(f'  {c.name:<8}  {c.summary}' for c in commands)
        for title, commands in GROUPS.items()
    ]
    sections.append('typical day:\n' + indent(TYPICAL_DAY, '  '))
    sections.append('Options of a command: aoc COMMAND --help')
    return '\n\n'.join(sections)


def _positive(convert):
    def parse(text: str):
        try:
            number = convert(text)
        except ValueError as error:
            raise argparse.ArgumentTypeError(f'{text!r} is not a number') from error
        if not number > 0:
            raise argparse.ArgumentTypeError('must be greater than 0')
        return number
    return parse


def _new_parser(create, *args, **kwargs) -> argparse.ArgumentParser:
    parser = create(*args, add_help=False, formatter_class=argparse.RawDescriptionHelpFormatter, **kwargs)
    # Works like always, but doesn't need a section of its own in the help.
    parser.add_argument('-h', '--help', action='help', help=argparse.SUPPRESS)
    parser.suggest_on_error = True  # used by Python 3.14+, ignored before
    return parser


def build_parser() -> argparse.ArgumentParser:
    parser = _new_parser(
        argparse.ArgumentParser, prog='aoc', usage='%(prog)s COMMAND [options]',
        description='Solve Advent of Code puzzles: download, run, check and submit.',
        epilog=_overview())
    # The commands are listed in the epilog, because argparse can't group them.
    commands = parser.add_subparsers(dest='command', prog='aoc', help=argparse.SUPPRESS)

    for group in GROUPS.values():
        for command in group:
            subparser = _new_parser(
                commands.add_parser, command.name, usage='%(prog)s [options]',
                description=command.description,
                epilog='examples:\n' + indent(command.examples, '  ') if command.examples else None)
            command.add_options(subparser)
    return parser
