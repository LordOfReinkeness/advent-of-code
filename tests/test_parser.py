import sys

import pytest

from aoc.cli import App, main
from aoc.parser import GROUPS, build_parser

COMMANDS = [command for group in GROUPS.values() for command in group]


@pytest.fixture
def help_of(capsys):
    def get(*argv):
        with pytest.raises(SystemExit) as stop:
            build_parser().parse_args([*argv, '--help'])
        assert stop.value.code == 0
        return ' '.join(capsys.readouterr().out.split())
    return get


@pytest.mark.parametrize('command', COMMANDS, ids=lambda c: c.name)
def test_every_command_is_listed_described_and_exists(help_of, command):
    assert f'{command.name} {command.summary}' in help_of()
    assert command.description in help_of(command.name)
    assert callable(getattr(App, command.name))


def test_without_a_command_the_help_is_shown(capsys):
    assert main([]) == 1
    output = capsys.readouterr().out
    assert 'typical day:' in output
    assert 'SUPPRESS' not in output


def test_default_texts(help_of):
    assert 'first unsolved part, or both if solved' in help_of('run')
    assert 'or both if solved' not in help_of('submit')
    assert 'not fully solved' in help_of('sync')
    assert 'today' not in help_of('sync')
    assert 'all years' in help_of('status')
    assert 'rejected, too low or too high' in help_of('submit')


def test_defaults():
    args = build_parser().parse_args(['bench'])
    assert (args.year, args.day, args.part) == (None, None, None)
    assert (args.repetitions, args.timeout) == (5, 60)

    args = build_parser().parse_args(['run', '-y', '2024', '-d', '5', '-p', '2', '-t', '-D', '--memory'])
    assert (args.year, args.day, args.part) == (2024, 5, 2)
    assert args.test and args.debug and args.memory and not args.profile


@pytest.mark.parametrize('argv', [
    ['run', '--memory', '--profile'], ['run', '-p', '3'], ['run', '-d', 'x'], ['unknown'],
    ['bench', '-n', 'x'],
])
def test_invalid_arguments(argv):
    with pytest.raises(SystemExit) as stop:
        build_parser().parse_args(argv)
    assert stop.value.code == 2


@pytest.mark.skipif(sys.version_info < (3, 14), reason='needs Python 3.14')
def test_typo_gets_a_suggestion(capsys):
    with pytest.raises(SystemExit):
        build_parser().parse_args(['stauts'])
    assert "maybe you meant 'status'" in capsys.readouterr().err
