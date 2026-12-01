import pdb

import pytest

from aoc import debug
from aoc.cli import App, main
from aoc.client import Reply, ReplyKind
from aoc.puzzle import day_folder

DATE = ['-y', '2024', '-d', '5']

SOLUTION = '''from aoc import debug

at_import = bool(debug)
flag = debug


def main(data):
    debug.print('debug output')
    debug.breakpoint()
    return f'{at_import} {bool(flag)}'
'''


class FakeClient:
    def __init__(self):
        self.submitted = []

    def submit(self, year, day, part, answer):
        self.submitted.append(answer)
        return Reply(ReplyKind.WRONG, '')


@pytest.fixture
def client():
    return FakeClient()


@pytest.fixture
def stops(monkeypatch):
    """Records where a breakpoint stopped instead of opening the debugger."""
    stopped_in = []
    monkeypatch.setattr(pdb.Pdb, 'set_trace', lambda self, frame: stopped_in.append(frame.f_code.co_name))
    return stopped_in


@pytest.fixture
def aoc(tmp_path, client, stops):
    folder = day_folder(tmp_path, 2024, 5)
    folder.mkdir(parents=True)
    (folder / 'part_1.py').write_text(SOLUTION)
    (folder / 'input.txt').write_text('1\n')
    return lambda *argv: main(list(argv), App(tmp_path, lambda root: client))


def test_off_by_default(aoc, stops, capsys):
    aoc('run', *DATE)

    output = capsys.readouterr().out
    assert 'Part 1: False False' in output
    assert 'debug output' not in output
    assert stops == []


@pytest.mark.parametrize('option', ['--debug', '-D'])
def test_on_for_module_level_and_main(aoc, stops, capsys, option):
    aoc('run', *DATE, option)

    output = capsys.readouterr().out
    assert 'Part 1: True True' in output
    assert 'debug output' in output
    assert '--debug distorts these numbers' in output
    assert stops == ['main']


def test_reset_after_a_run(aoc):
    aoc('run', *DATE, '--debug')
    assert not debug


def test_reset_after_an_error(aoc, tmp_path):
    (day_folder(tmp_path, 2024, 5) / 'part_1.py').write_text('def main(data):\n    raise KeyError\n')

    with pytest.raises(KeyError):
        aoc('run', *DATE, '--debug')
    assert not debug


def test_submit_is_never_in_debug_mode(aoc, client, stops, monkeypatch):
    monkeypatch.setattr(debug, 'enabled', True)

    aoc('submit', *DATE)
    assert client.submitted == ['False False']
    assert stops == []


def test_submit_has_no_debug_option(aoc, client):
    with pytest.raises(SystemExit):
        aoc('submit', *DATE, '--debug')
    assert client.submitted == []
