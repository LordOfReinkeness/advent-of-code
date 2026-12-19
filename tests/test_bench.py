import os
import time

import pytest

from aoc.bench import benchmark
from aoc.cli import App, main
from aoc.puzzle import PuzzleId, day_folder
from aoc.runner import RunnerError, run
from aoc.state import Result, State

PART_1 = PuzzleId(2024, 5, 1)
PART_2 = PuzzleId(2024, 5, 2)
DATE = ['-y', '2024', '-d', '5']

SOLVE = '''def parse_input(data):
    return data.split()


def solve(data):
    return len(data)
'''
MAIN = 'def main(data):\n    return data.strip()\n'


def no_client(root):
    raise AssertionError('must not use the network')


@pytest.fixture
def folder(tmp_path):
    folder = day_folder(tmp_path, 2024, 5)
    folder.mkdir(parents=True)
    (folder / 'input.txt').write_text('a b c\n')
    (folder / 'part_1.py').write_text(SOLVE)
    (folder / 'part_2.py').write_text(MAIN)
    return folder


@pytest.fixture
def aoc(tmp_path):
    return lambda *argv: main(list(argv), App(tmp_path, no_client))


def test_solve_gets_parsed_data(tmp_path, folder):
    result = run(tmp_path, PART_1, 'a b c\n')

    assert result.value == 3
    assert result.parse_usage is not None


def test_main_gets_raw_data(tmp_path, folder):
    result = run(tmp_path, PART_2, 'a b c\n')

    assert result.value == 'a b c'
    assert result.parse_usage is None


def test_solve_is_preferred(tmp_path, folder):
    (folder / 'part_1.py').write_text(SOLVE + '\n\ndef main(data):\n    return "main"\n')

    assert run(tmp_path, PART_1, 'a b c\n').value == 3


@pytest.mark.parametrize('code', ['def solve(data):\n    return 1\n', 'x = 1\n'])
def test_incomplete_solution_is_refused(tmp_path, folder, code):
    (folder / 'part_1.py').write_text(code)

    with pytest.raises(RunnerError):
        run(tmp_path, PART_1, '')


def test_input_parse_without_import(tmp_path, folder):
    (folder / 'input_parse.py').write_text('def parse_input(data):\n    return data.split()\n')
    (folder / 'part_1.py').write_text('def solve(data):\n    return data\n')

    assert run(tmp_path, PART_1, 'a b\n').value == ['a', 'b']


def test_input_parse_without_function_is_refused(tmp_path, folder):
    (folder / 'input_parse.py').write_text('x = 1\n')
    (folder / 'part_1.py').write_text('def solve(data):\n    return data\n')

    with pytest.raises(RunnerError, match='no parse_input'):
        run(tmp_path, PART_1, '')


def test_old_absolute_import_of_input_parse(tmp_path, folder):
    (folder / 'input_parse.py').write_text('def parse_input(data):\n    return "parsed"\n')
    (folder / 'part_1.py').write_text(
        'from challenges._2024._5.input_parse import parse_input\n\n\ndef solve(data):\n    return data\n')

    assert run(tmp_path, PART_1, '').value == 'parsed'


def test_parts_import_shared_code(tmp_path, folder):
    (folder / 'shared.py').write_text('def double(x):\n    return 2 * x\n')
    (folder / 'part_1.py').write_text(SOLVE + '\nfrom .shared import double\n\n\ndef solve(data):\n'
                                               '    return double(len(data))\n')
    (folder / 'part_2.py').write_text('from .shared import double\n\n\ndef main(data):\n'
                                      '    return double(int(data))\n')

    assert run(tmp_path, PART_1, 'a b c\n').value == 6
    assert run(tmp_path, PART_2, '5').value == 10


def test_edited_shared_code_is_read_again(tmp_path, folder):
    (folder / 'part_2.py').write_text('from .shared import VALUE\n\n\ndef main(data):\n    return VALUE\n')
    (folder / 'shared.py').write_text('VALUE = 1\n')
    assert run(tmp_path, PART_2, '').value == 1

    (folder / 'shared.py').write_text('VALUE = 22\n')
    assert run(tmp_path, PART_2, '').value == 22


def test_run_shows_parse_and_solve(aoc, folder, capsys):
    aoc('run', *DATE)
    labels = [line.split()[0] for line in capsys.readouterr().out.splitlines() if line.strip()]
    assert labels == ['──', 'Part', 'wall', 'Parse', 'Solve']


def test_benchmark_numbers(tmp_path, folder):
    result = benchmark(tmp_path, PART_1, repetitions=3, timeout=30)

    assert result.status == 'ok'
    assert result.value == '3'
    assert len(result.walls) == len(result.parses) == 3
    assert 0 < result.minimum <= result.median
    assert result.parse <= result.median
    assert result.peak_rss > 1024 ** 2


def test_benchmark_without_parse_time(tmp_path, folder):
    result = benchmark(tmp_path, PART_2, repetitions=1, timeout=30)

    assert result.value == 'a b c'
    assert result.parse is None


def test_every_run_has_its_own_process(tmp_path, folder):
    log = tmp_path / 'pids.txt'
    (folder / 'part_2.py').write_text(
        f'import os\n\n\ndef main(data):\n    open({str(log)!r}, "a").write(str(os.getpid()) + "\\n")\n')

    benchmark(tmp_path, PART_2, repetitions=3, timeout=30)
    pids = log.read_text().split()
    assert len(pids) == len(set(pids)) == 3
    assert str(os.getpid()) not in pids


def test_timeout_stops_the_process(tmp_path, folder):
    (folder / 'part_2.py').write_text('import time\n\n\ndef main(data):\n    time.sleep(60)\n')

    start = time.perf_counter()
    result = benchmark(tmp_path, PART_2, repetitions=3, timeout=1)
    assert result.status == 'timeout'
    assert time.perf_counter() - start < 10


def test_error_is_reported(tmp_path, folder):
    (folder / 'part_2.py').write_text('def main(data):\n    raise KeyError("bug")\n')

    result = benchmark(tmp_path, PART_2, repetitions=3, timeout=30)
    assert result.status == 'error'
    assert "KeyError: 'bug'" in result.error


def test_output_of_a_solution_is_hidden(tmp_path, folder, capfd):
    (folder / 'part_2.py').write_text('def main(data):\n    print("noise")\n    return 1\n')

    assert benchmark(tmp_path, PART_2, repetitions=1, timeout=30).value == '1'
    assert 'noise' not in capfd.readouterr().out


def test_debug_is_off(tmp_path, folder):
    (folder / 'part_2.py').write_text('from aoc import debug\n\n\ndef main(data):\n    return bool(debug)\n')

    assert benchmark(tmp_path, PART_2, repetitions=1, timeout=30).value == 'False'


def test_command_measures_solved_parts_and_keeps_the_state(aoc, folder, tmp_path, capsys):
    state = State.load(tmp_path / 'state.json')
    state.record_attempt(PART_1, 3, Result.CORRECT)
    state.ensure(PART_2)
    before = (tmp_path / 'state.json').read_text()

    assert aoc('bench', '-y', '2024', '-n', '1') == 0
    output = capsys.readouterr().out
    assert 'match' in output
    assert 'open' not in output

    assert aoc('bench', *DATE, '-n', '1') == 0
    assert 'open' in capsys.readouterr().out
    assert (tmp_path / 'state.json').read_text() == before


def test_command_reports_a_different_answer(aoc, folder, tmp_path, capsys):
    State.load(tmp_path / 'state.json').record_attempt(PART_1, 99, Result.CORRECT)

    assert aoc('bench', *DATE, '-n', '1') == 1
    assert 'DIFFERS: 3' in capsys.readouterr().out


def test_missing_input_is_not_downloaded(aoc, folder, tmp_path, capsys):
    State.load(tmp_path / 'state.json').ensure(PART_1)
    (folder / 'input.txt').unlink()

    assert aoc('bench', *DATE) == 1
    assert 'no input' in capsys.readouterr().out


@pytest.mark.parametrize('options', [['-n', '0'], ['--timeout', '0'], ['-n', 'x']])
def test_invalid_options(aoc, options):
    with pytest.raises(SystemExit):
        aoc('bench', *options)
