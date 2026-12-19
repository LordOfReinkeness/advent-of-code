import pytest

from aoc import testdata
from aoc.bench import benchmark
from aoc.cli import App, main
from aoc.client import Reply, ReplyKind
from aoc.puzzle import PuzzleId, day_folder

DATE = ['-y', '2024', '-d', '5']

SOLUTION = '''from aoc import testdata

from .shared import SHARED_SEES

at_import = bool(testdata)


def main(data):
    return f'{at_import} {SHARED_SEES} {bool(testdata)}'
'''

SHARED = 'from aoc import testdata\n\nSHARED_SEES = bool(testdata)\n'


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
def folder(tmp_path):
    folder = day_folder(tmp_path, 2024, 5)
    folder.mkdir(parents=True)
    (folder / 'part_1.py').write_text(SOLUTION)
    (folder / 'shared.py').write_text(SHARED)
    (folder / 'input.txt').write_text('1\n')
    (folder / 'testdata.txt').write_text('2\n')
    return folder


@pytest.fixture
def aoc(tmp_path, client, folder):
    return lambda *argv: main(list(argv), App(tmp_path, lambda root: client))


def test_off_for_the_real_input(aoc, capsys):
    aoc('run', *DATE)
    assert 'Part 1: False False False' in capsys.readouterr().out


@pytest.mark.parametrize('option', ['--test', '-t'])
def test_on_for_the_example_everywhere(aoc, capsys, option):
    aoc('run', *DATE, option)
    assert 'Part 1: True True True' in capsys.readouterr().out


def test_reset_after_a_run(aoc):
    aoc('run', *DATE, '--test')
    assert not testdata


def test_reset_after_an_error(aoc, folder):
    (folder / 'part_1.py').write_text('def main(data):\n    raise KeyError\n')

    with pytest.raises(KeyError):
        aoc('run', *DATE, '--test')
    assert not testdata


def test_submit_never_uses_it(aoc, client, monkeypatch):
    monkeypatch.setattr(testdata, 'enabled', True)

    aoc('submit', *DATE)
    assert client.submitted == ['False False False']


def test_bench_never_uses_it(tmp_path, folder):
    result = benchmark(tmp_path, PuzzleId(2024, 5, 1), repetitions=1, timeout=30)
    assert result.value == 'False False False'
