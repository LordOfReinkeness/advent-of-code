import io

import pytest

from aoc.cli import App, main
from aoc.puzzle import day_folder
from aoc.style import paint


class Terminal(io.StringIO):
    def isatty(self):
        return True


@pytest.fixture(autouse=True)
def environment(monkeypatch):
    monkeypatch.delenv('NO_COLOR', raising=False)
    monkeypatch.setenv('TERM', 'xterm')


def test_color_in_a_terminal():
    assert paint('text', 'bold', 'red', stream=Terminal()) == '\033[1;31mtext\033[0m'


def test_no_color_in_a_pipe():
    assert paint('text', 'red', stream=io.StringIO()) == 'text'


@pytest.mark.parametrize('name, value', [('NO_COLOR', '1'), ('TERM', 'dumb')])
def test_color_can_be_switched_off(monkeypatch, name, value):
    monkeypatch.setenv(name, value)
    assert paint('text', 'red', stream=Terminal()) == 'text'


def test_prints_of_a_solution_appear_between_header_and_answer(tmp_path, capsys):
    folder = day_folder(tmp_path, 2024, 5)
    folder.mkdir(parents=True)
    (folder / 'input.txt').write_text('1\n')
    (folder / 'part_1.py').write_text('def main(data):\n    print("noise")\n    return 42\n')

    main(['run', '-y', '2024', '-d', '5'], App(tmp_path, lambda root: None))
    output = capsys.readouterr().out
    assert output.index('2024 day 5 part 1') < output.index('noise') < output.index('Part 1: 42')
