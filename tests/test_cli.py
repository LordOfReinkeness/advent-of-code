import pytest

from aoc.cli import App, main
from aoc.client import ClientError, PuzzlePage, Reply, ReplyKind
from aoc.puzzle import PuzzleId, day_folder
from aoc.state import Result, State

PART_1 = PuzzleId(2024, 5, 1)
PART_2 = PuzzleId(2024, 5, 2)
DATE = ['-y', '2024', '-d', '5']


class FakeClient:
    def __init__(self):
        self.page = PuzzlePage(parts=['part one\n'], answers=[], logged_in=True)
        self.reply = None
        self.input_error = None
        self.submitted = []

    def puzzle_page(self, year, day):
        return self.page

    def input(self, year, day):
        if self.input_error:
            raise self.input_error
        return '1\n2\n'

    def submit(self, year, day, part, answer):
        self.submitted.append((part, answer))
        return self.reply


@pytest.fixture
def client():
    return FakeClient()


@pytest.fixture
def folder(tmp_path):
    return day_folder(tmp_path, 2024, 5)


@pytest.fixture
def aoc(tmp_path, client):
    """Runs a command the way the shell would, each time with a fresh app."""
    return lambda *argv: main(list(argv), App(tmp_path, lambda root: client))


@pytest.fixture
def state(tmp_path):
    return lambda: State.load(tmp_path / 'state.json')


@pytest.fixture
def solutions(folder):
    """Part 1 returns 42 and part 2 returns 43, on any input."""
    folder.mkdir(parents=True)
    (folder / 'part_1.py').write_text('def main(data):\n    return 42\n')
    (folder / 'part_2.py').write_text('def main(data):\n    return 43\n')
    (folder / 'input.txt').write_text('1\n2\n')
    return folder


def test_init_creates_a_day(aoc, folder, state):
    assert aoc('init', *DATE) == 0

    assert sorted(p.name for p in folder.iterdir()) == [
        'Puzzle_1.md', 'expected.json', 'input.txt', 'input_parse.py',
        'part_1.py', 'part_2.py', 'shared.py', 'testdata.txt']
    assert (folder / 'input.txt').read_text() == '1\n2\n'
    assert state().is_known(PART_1)
    assert not state().is_known(PART_2)


def test_new_day_runs_as_created(aoc, folder, capsys):
    aoc('init', *DATE)
    (folder / 'shared.py').write_text('def count(data):\n    return len(data)\n')
    (folder / 'part_1.py').write_text('from .shared import count\n\n\ndef solve(data):\n    return count(data)\n')

    assert aoc('run', *DATE, '-p', '1') == 0
    assert 'Part 1: 2' in capsys.readouterr().out


def test_failed_init_leaves_nothing_behind_and_can_be_retried(aoc, client, folder, state, capsys):
    client.input_error = ClientError('no network')
    assert aoc('init', *DATE) == 1
    assert 'no network' in capsys.readouterr().err
    assert not folder.exists()
    assert not state().is_known(PART_1)

    client.input_error = None
    assert aoc('init', *DATE) == 0
    assert (folder / 'input.txt').exists()


def test_init_keeps_existing_files_and_answers(aoc, solutions, state):
    state().record_attempt(PART_1, 42, Result.CORRECT)
    before = (solutions / 'part_1.py').read_text()

    assert aoc('init', *DATE) == 0

    assert (solutions / 'part_1.py').read_text() == before
    assert (solutions / 'Puzzle_1.md').exists()
    assert state().answer(PART_1) == '42'


def test_init_restores_puzzle_2_once_it_is_unlocked(aoc, client, solutions, state):
    client.page = PuzzlePage(parts=['part one\n', 'part two\n'], answers=['42'], logged_in=True)
    (solutions / 'Puzzle_1.md').write_text('my notes\n')
    state().ensure(PART_2)

    assert aoc('init', *DATE) == 0
    assert (solutions / 'Puzzle_2.md').read_text() == 'part two\n'
    assert (solutions / 'Puzzle_1.md').read_text() == 'my notes\n'


def test_init_restores_both_texts_in_a_fresh_clone(aoc, client, solutions):
    client.page = PuzzlePage(parts=['part one\n', 'part two\n'], answers=['42'], logged_in=True)

    assert aoc('init', *DATE) == 0
    assert (solutions / 'Puzzle_1.md').exists()
    assert (solutions / 'Puzzle_2.md').exists()


def test_init_needs_no_cookie_without_a_download(tmp_path, solutions):
    (solutions / 'Puzzle_1.md').write_text('part one\n')

    def no_client(root):
        raise ClientError('cookie is missing')

    assert main(['init', *DATE], App(tmp_path, no_client)) == 0
    assert (solutions / 'testdata.txt').read_text() == ''


def test_missing_test_data_is_created_but_not_run(aoc, solutions, capsys):
    assert aoc('run', *DATE, '--test') == 1
    captured = capsys.readouterr()
    assert 'paste the example' in captured.err
    assert 'Part 1' not in captured.out
    assert (solutions / 'testdata.txt').read_text() == ''


def test_test_run_names_its_example(aoc, solutions, capsys):
    (solutions / 'testdata.txt').write_text('a\n')
    aoc('run', *DATE, '--test', '-p', '2')
    assert 'testdata.txt' in capsys.readouterr().out

    (solutions / 'testdata_2.txt').write_text('b\n')
    aoc('run', *DATE, '--test', '-p', '2')
    assert 'testdata_2.txt' in capsys.readouterr().out


def test_run_picks_the_first_unsolved_part(aoc, solutions, state, capsys):
    aoc('run', *DATE)
    assert 'Part 1: 42' in capsys.readouterr().out

    state().record_attempt(PART_1, 42, Result.CORRECT)
    aoc('run', *DATE)
    output = capsys.readouterr().out
    assert 'Part 2: 43' in output
    assert 'Part 1' not in output


def test_solved_part_can_be_rerun(aoc, solutions, state, capsys):
    state().record_attempt(PART_1, 42, Result.CORRECT)
    state().record_attempt(PART_2, 99, Result.CORRECT)

    aoc('run', *DATE, '-p', '1')
    assert 'Matches the saved answer' in capsys.readouterr().out
    aoc('run', *DATE, '-p', '2')
    assert 'differs from the saved answer 99' in capsys.readouterr().out
    assert state().answer(PART_2) == '99'


def test_run_downloads_a_missing_input(aoc, solutions):
    (solutions / 'input.txt').unlink()

    assert aoc('run', *DATE) == 0
    assert (solutions / 'input.txt').read_text() == '1\n2\n'


def test_empty_test_data_is_refused(aoc, solutions, capsys):
    (solutions / 'testdata.txt').write_text('')

    assert aoc('run', *DATE, '--test') == 1
    assert 'testdata.txt' in capsys.readouterr().err


def test_submit_has_no_test_option(aoc, client, solutions):
    with pytest.raises(SystemExit):
        aoc('submit', *DATE, '--test')
    assert client.submitted == []


def test_correct_answer_is_saved_and_unlocks_part_2(aoc, client, solutions, state):
    client.reply = Reply(ReplyKind.CORRECT, '')
    client.page = PuzzlePage(parts=['part one\n', 'part two\n'], answers=['42'], logged_in=True)

    assert aoc('submit', *DATE) == 0

    assert client.submitted == [(1, '42')]
    assert state().answer(PART_1) == '42'
    assert state().is_known(PART_2)
    assert (solutions / 'Puzzle_2.md').read_text() == 'part two\n'


def test_answer_is_kept_if_fetching_part_2_fails(aoc, client, solutions, state, monkeypatch):
    client.reply = Reply(ReplyKind.CORRECT, '')

    def fail(year, day):
        raise ClientError('no network')

    monkeypatch.setattr(client, 'puzzle_page', fail)

    assert aoc('submit', *DATE) == 1
    assert state().answer(PART_1) == '42'


def test_rejected_value_is_not_submitted_again(aoc, client, solutions, state):
    client.reply = Reply(ReplyKind.TOO_LOW, '')
    assert aoc('submit', *DATE) == 1
    assert aoc('submit', *DATE) == 1
    assert client.submitted == [(1, '42')]

    assert aoc('submit', *DATE, '--force') == 1
    assert len(client.submitted) == 2
    assert state().answer(PART_1) is None


def test_solved_part_is_not_submitted_even_with_force(aoc, client, solutions, state):
    state().record_attempt(PART_1, 42, Result.CORRECT)

    assert aoc('submit', *DATE, '-p', '1', '--force') == 1
    assert client.submitted == []


@pytest.mark.parametrize('kind', [ReplyKind.COOLDOWN, ReplyKind.WRONG_LEVEL, ReplyKind.UNKNOWN])
def test_replies_without_verdict_do_not_change_the_state(aoc, client, solutions, state, kind):
    client.reply = Reply(kind, 'reply text')

    assert aoc('submit', *DATE) == 1
    assert state().attempts(PART_1) == []


def test_unknown_reply_is_saved(aoc, client, solutions, tmp_path):
    client.reply = Reply(ReplyKind.UNKNOWN, 'reply text')

    aoc('submit', *DATE)
    assert (tmp_path / '.aoc' / 'last-error.md').read_text() == 'reply text\n'


def test_sync_fills_gaps_and_reports_conflicts(aoc, client, state, capsys):
    state().record_attempt(PART_1, 1, Result.CORRECT)
    client.page = PuzzlePage(parts=['a', 'b'], answers=['42', '43'], logged_in=True)

    assert aoc('sync', *DATE) == 1
    assert 'CONFLICT' in capsys.readouterr().out
    assert state().answer(PART_1) == '1'
    assert state().answer(PART_2) == '43'


def test_sync_without_login_changes_nothing(aoc, client, state):
    client.page = PuzzlePage(parts=['a'], answers=[], logged_in=False)

    assert aoc('sync', *DATE) == 1
    assert state().puzzles() == []


def test_status(aoc, state, capsys):
    state().record_attempt(PART_1, 42, Result.CORRECT)
    state().ensure(PART_2)

    assert aoc('status') == 0
    output = capsys.readouterr().out
    assert '2024: 1 parts solved' in output
    assert 'open' in output


def test_errors_in_a_solution_are_not_hidden(aoc, solutions):
    (solutions / 'part_1.py').write_text('def main(data):\n    raise ValueError("bug")\n')

    with pytest.raises(ValueError, match='bug'):
        aoc('run', *DATE)
