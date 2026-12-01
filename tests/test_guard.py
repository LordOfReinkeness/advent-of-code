from datetime import datetime, timedelta, timezone

import pytest

from aoc.cli import App, main
from aoc.client import PuzzlePage, Reply, ReplyKind
from aoc.guard import Cooldown, parse_wait, refuse_value
from aoc.puzzle import PuzzleId, day_folder
from aoc.state import State

PUZZLE = PuzzleId(2024, 5, 1)
DATE = ['-y', '2024', '-d', '5']
NOW = datetime(2026, 12, 1, 12, tzinfo=timezone.utc)


class FakeClient:
    def __init__(self):
        self.reply = Reply(ReplyKind.WRONG, '')
        self.submitted = []

    def puzzle_page(self, year, day):
        return PuzzlePage(parts=['text\n'], answers=[], logged_in=True)

    def input(self, year, day):
        return '1\n'

    def submit(self, year, day, part, answer):
        self.submitted.append(answer)
        return self.reply


@pytest.fixture
def client():
    return FakeClient()


@pytest.fixture
def aoc(tmp_path, client):
    return lambda *argv: main(list(argv), App(tmp_path, lambda root: client))


@pytest.fixture
def folder(tmp_path):
    folder = day_folder(tmp_path, 2024, 5)
    folder.mkdir(parents=True)
    (folder / 'input.txt').write_text('real\n')
    (folder / 'testdata.txt').write_text('example\n')
    for part in (1, 2):
        (folder / f'part_{part}.py').write_text('def main(data):\n    return data.strip()\n')
    return folder


@pytest.mark.parametrize('value', [None, '', '  \n', 'AOC 2024 day 5 part 1'])
def test_refused_values(value):
    assert refuse_value(PUZZLE, value)


@pytest.mark.parametrize('value', [0, 42, -1, '64,29', 'ABC', 'AOC 2024 day 5 part 2'])
def test_allowed_values(value):
    assert refuse_value(PUZZLE, value) is None


@pytest.mark.parametrize('text, seconds', [
    ('one minute', 60), ('5 minutes', 300), ('ten minutes', 600), ('4m 32s', 272),
    ('32s', 32), ('1m', 60), ('1h 2m 3s', 3723), ('30 seconds', 30),
])
def test_parse_wait(text, seconds):
    assert parse_wait(text) == timedelta(seconds=seconds)


@pytest.mark.parametrize('text', ['', 'a while', 'some minutes'])
def test_unknown_wait(text):
    assert parse_wait(text) is None


def test_cooldown_ends(tmp_path):
    cooldown = Cooldown(tmp_path / '.aoc' / 'cooldown.json')
    cooldown.start(PUZZLE, '5 minutes', NOW)

    assert cooldown.remaining(PUZZLE, NOW + timedelta(minutes=4)) is not None
    assert cooldown.remaining(PUZZLE, NOW + timedelta(minutes=5)) is None
    assert cooldown.remaining(PuzzleId(2024, 6, 1), NOW) is None


@pytest.mark.parametrize('content', ['', '[]', '{"2024 day 5 part 1": 3}', '{"2024 day 5 part 1": "x"}'])
def test_broken_cooldown_file_is_ignored(tmp_path, content):
    path = tmp_path / 'cooldown.json'
    path.write_text(content)

    assert Cooldown(path).remaining(PUZZLE) is None


@pytest.mark.parametrize('code', ['return None', 'return ""', 'return "AOC 2024 day 5 part 1"'])
def test_useless_value_is_not_submitted_even_with_force(aoc, client, folder, code):
    (folder / 'part_1.py').write_text(f'def main(data):\n    {code}\n')

    assert aoc('submit', *DATE, '--force') == 1
    assert client.submitted == []


def test_untouched_day_is_not_submitted(aoc, client, tmp_path, capsys):
    aoc('init', *DATE)
    solution = day_folder(tmp_path, 2024, 5) / 'part_1.py'
    # Replaces the import, which would load the real challenges package.
    rest = solution.read_text().splitlines()[1:]
    solution.write_text('\n'.join(['parse_input = str.split', *rest]))

    assert aoc('submit', *DATE) == 1
    assert 'template text' in capsys.readouterr().err
    assert client.submitted == []


@pytest.mark.parametrize('kind', [ReplyKind.TOO_LOW, ReplyKind.COOLDOWN])
def test_cooldown_blocks_the_next_submission(aoc, client, folder, capsys, kind):
    client.reply = Reply(kind, '', '5 minutes')
    aoc('submit', *DATE)
    assert len(client.submitted) == 1

    assert aoc('submit', *DATE, '--force') == 1
    assert len(client.submitted) == 1
    assert 'Too early' in capsys.readouterr().err


def test_example_pass(aoc, folder, capsys):
    (folder / 'expected.json').write_text('{"1": "example", "2": null}')

    assert aoc('run', *DATE, '--test') == 0
    assert 'PASS' in capsys.readouterr().out


def test_example_fail(aoc, folder, capsys):
    (folder / 'expected.json').write_text('{"1": "other", "2": null}')

    assert aoc('run', *DATE, '--test') == 1
    assert 'FAIL: expected other' in capsys.readouterr().out


def test_expected_number(aoc, folder):
    (folder / 'part_1.py').write_text('def main(data):\n    return 42\n')
    (folder / 'expected.json').write_text('{"1": 42}')

    assert aoc('run', *DATE, '--test') == 0


def test_unknown_expected_result(aoc, folder, capsys):
    (folder / 'expected.json').write_text('{"1": null, "2": null}')

    assert aoc('run', *DATE, '--test') == 0
    output = capsys.readouterr().out
    assert 'No expected result' in output
    assert 'PASS' not in output


def test_old_day_without_expected_file(aoc, folder, capsys):
    assert aoc('run', *DATE, '--test') == 0
    output = capsys.readouterr().out
    assert 'Part 1: example' in output
    assert 'expected' not in output.lower()


@pytest.mark.parametrize('content', ['{', '[]'])
def test_broken_expected_file(aoc, folder, capsys, content):
    (folder / 'expected.json').write_text(content)

    assert aoc('run', *DATE, '--test') == 1
    captured = capsys.readouterr()
    assert 'expected.json' in captured.err
    assert 'Part 1: example' in captured.out


def test_part_2_can_have_its_own_example(aoc, folder, capsys):
    aoc('run', *DATE, '--test', '-p', '2')
    assert 'Part 2: example' in capsys.readouterr().out

    (folder / 'testdata_2.txt').write_text('second example\n')
    aoc('run', *DATE, '--test', '-p', '2')
    assert 'Part 2: second example' in capsys.readouterr().out
    aoc('run', *DATE, '--test', '-p', '1')
    assert 'Part 1: example' in capsys.readouterr().out


def test_failing_example_does_not_block_submit(aoc, client, folder):
    (folder / 'expected.json').write_text('{"1": "other"}')

    aoc('submit', *DATE)
    assert client.submitted == ['real']


def test_test_runs_do_not_change_the_state(aoc, folder, tmp_path):
    aoc('run', *DATE, '--test')
    assert State.load(tmp_path / 'state.json').puzzles() == []
