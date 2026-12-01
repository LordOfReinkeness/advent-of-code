import json

import pytest

from aoc.puzzle import PuzzleId
from aoc.state import Result, State, StateError

PUZZLE = PuzzleId(2025, 9, 2)


@pytest.fixture
def path(tmp_path):
    return tmp_path / 'state.json'


@pytest.fixture
def state(path):
    return State.load(path)


def test_missing_file_is_empty_and_not_created_by_loading(path):
    assert not State.load(path).is_known(PUZZLE)
    assert not path.exists()


def test_ensure_adds_an_open_record(state, path):
    state.ensure(PUZZLE)

    reloaded = State.load(path)
    assert reloaded.is_known(PUZZLE)
    assert reloaded.answer(PUZZLE) is None
    assert reloaded.attempts(PUZZLE) == []


def test_ensure_never_resets_an_answer(state, path):
    state.record_attempt(PUZZLE, 42, Result.CORRECT)

    reloaded = State.load(path)
    before = path.read_text()
    reloaded.ensure(PUZZLE)

    assert State.load(path).answer(PUZZLE) == '42'
    assert path.read_text() == before


def test_parts_do_not_affect_each_other(state, path):
    part_1 = PuzzleId(2025, 9, 1)
    state.record_attempt(part_1, 42, Result.CORRECT)
    state.ensure(PUZZLE)
    state.record_attempt(PUZZLE, 7, Result.WRONG)

    reloaded = State.load(path)
    assert reloaded.answer(part_1) == '42'
    assert reloaded.answer(PUZZLE) is None


def test_correct_attempt_sets_answer_and_utc_time(state, path):
    state.record_attempt(PUZZLE, 42, Result.CORRECT)

    record = json.loads(path.read_text())['years']['2025']['9']['2']
    assert record['answer'] == '42'
    assert record['solved_at'].endswith('+00:00')
    assert record['attempts'] == [
        {'value': '42', 'result': 'correct', 'at': record['solved_at']}
    ]


def test_solved_part_accepts_no_further_attempts(state):
    state.record_attempt(PUZZLE, 42, Result.CORRECT)

    with pytest.raises(StateError):
        state.record_attempt(PUZZLE, 43, Result.WRONG)
    assert state.answer(PUZZLE) == '42'
    assert 'already solved' in state.check_candidate(PUZZLE, 43)


def test_unknown_verdict_is_refused(state):
    with pytest.raises(ValueError):
        state.record_attempt(PUZZLE, 42, 'maybe')
    assert not state.is_known(PUZZLE)


def test_rejected_value_is_refused(state):
    state.record_attempt(PUZZLE, 42, Result.WRONG)

    assert 'already rejected' in state.check_candidate(PUZZLE, '42')
    assert state.check_candidate(PUZZLE, 41) is None
    assert state.check_candidate(PUZZLE, 43) is None


@pytest.mark.parametrize('value, allowed', [
    (9, False), (10, False), (11, True), (99, True), (100, False), (101, False), (-5, False),
])
def test_bounds(state, value, allowed):
    state.record_attempt(PUZZLE, 10, Result.TOO_LOW)
    state.record_attempt(PUZZLE, 100, Result.TOO_HIGH)

    assert (state.check_candidate(PUZZLE, value) is None) is allowed


def test_non_numeric_values_ignore_bounds(state):
    state.record_attempt(PUZZLE, 10, Result.TOO_LOW)
    state.record_attempt(PUZZLE, '64,28', Result.WRONG)

    assert state.check_candidate(PUZZLE, '64,29') is None
    assert 'already rejected' in state.check_candidate(PUZZLE, '64,28')


def test_non_numeric_answer_is_kept(state, path):
    state.record_attempt(PUZZLE, '64,29', Result.CORRECT)

    assert State.load(path).answer(PUZZLE) == '64,29'


def test_file_is_sorted_numerically(state, path):
    for puzzle in [PuzzleId(2025, 10, 1), PuzzleId(2025, 9, 2), PuzzleId(2025, 9, 1),
                   PuzzleId(2023, 4, 1), PuzzleId(2023, 3, 1)]:
        state.ensure(puzzle)

    years = json.loads(path.read_text())['years']
    assert list(years) == ['2023', '2025']
    assert list(years['2023']) == ['3', '4']
    assert list(years['2025']) == ['9', '10']
    assert list(years['2025']['9']) == ['1', '2']


def test_saving_leaves_no_temporary_file(state, path):
    state.ensure(PUZZLE)

    assert list(path.parent.iterdir()) == [path]


@pytest.mark.parametrize('content', ['{"years": {}}', '{"version": 3, "years": {}}', '[]', '{"ver'])
def test_unreadable_file_is_refused_and_left_unchanged(path, content):
    path.write_text(content)

    with pytest.raises(StateError):
        State.load(path)
    assert path.read_text() == content


@pytest.mark.parametrize('year, day, part', [
    (2014, 1, 1), (2024, 0, 1), (2024, 26, 1), (2025, 13, 1), (2024, 1, 0), (2024, 1, 3),
])
def test_invalid_puzzle_is_refused(year, day, part):
    with pytest.raises(ValueError):
        PuzzleId(year, day, part)


def test_last_days_are_valid():
    PuzzleId(2024, 25, 2)
    PuzzleId(2025, 12, 2)
