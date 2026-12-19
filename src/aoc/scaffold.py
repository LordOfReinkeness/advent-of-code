"""Creates the files of a day. Never overwrites an existing file."""
from pathlib import Path

from aoc.guard import placeholder
from aoc.puzzle import PuzzleId, day_folder

PART_TEMPLATE = '''from aoc import debug, testdata


def solve(data):
    # data is the result of parse_input in input_parse.py.
    # Your solution for AOC {year} day {day} part {part} goes here

    return '{placeholder}'
'''

SHARED_TEMPLATE = '''"""Code for both parts. Import it in a part with: from .shared import ..."""
from aoc import debug, testdata
'''

PARSE_TEMPLATE = '''from aoc import debug


def parse_input(data: str):
    return [line for line in data.strip().split('\\n')]
'''

EXPECTED_TEMPLATE = '{"1": null, "2": null}\n'


def create_day(root: Path, year: int, day: int, get_client, part_2_unlocked: bool = False) -> list[Path]:
    """Create whatever is missing and return the new files.

    Everything is downloaded before the first file is written, so a failed
    download leaves nothing behind. get_client is only called for a download.
    """
    folder = day_folder(root, year, day)
    files = {
        folder / f'part_{part}.py': PART_TEMPLATE.format(
            year=year, day=day, part=part, placeholder=placeholder(PuzzleId(year, day, part)))
        for part in (1, 2)
    }
    files[folder / 'input_parse.py'] = PARSE_TEMPLATE
    files[folder / 'shared.py'] = SHARED_TEMPLATE
    files[folder / 'testdata.txt'] = ''
    files[folder / 'expected.json'] = EXPECTED_TEMPLATE

    texts = ['Puzzle_1.md', 'Puzzle_2.md'] if part_2_unlocked else ['Puzzle_1.md']
    if not all((folder / name).exists() for name in texts):
        for number, text in enumerate(get_client().puzzle_page(year, day).parts, start=1):
            files[folder / f'Puzzle_{number}.md'] = text
    if not (folder / 'input.txt').exists():
        files[folder / 'input.txt'] = get_client().input(year, day)

    return [path for path, content in files.items() if write_new(path, content)]


def write_new(path: Path, content: str) -> bool:
    """Write the file unless it exists. Returns whether it was written."""
    path.parent.mkdir(parents=True, exist_ok=True)
    try:
        with open(path, 'x', encoding='utf-8') as file:
            file.write(content)
    except FileExistsError:
        return False
    return True
