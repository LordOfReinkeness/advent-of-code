"""Creates the files of a day. Never overwrites an existing file."""
from pathlib import Path

from aoc.puzzle import day_folder

PART_TEMPLATE = '''from challenges._{year}._{day}.input_parse import parse_input


def main(data):
    data = parse_input(data)
    # Your solution for AOC {year} day {day} part {part} goes here

    return 'AOC {year} day {day} part {part}'
'''

PARSE_TEMPLATE = '''def parse_input(data: str):
    return [line for line in data.strip().split('\\n')]
'''


def create_day(root: Path, year: int, day: int, client) -> list[Path]:
    """Create whatever is missing and return the new files.

    Everything is downloaded before the first file is written, so a failed
    download leaves nothing behind.
    """
    folder = day_folder(root, year, day)
    files = {
        folder / f'part_{part}.py': PART_TEMPLATE.format(year=year, day=day, part=part)
        for part in (1, 2)
    }
    files[folder / 'input_parse.py'] = PARSE_TEMPLATE
    files[folder / 'testdata.txt'] = ''

    if not (folder / 'Puzzle_1.md').exists():
        for number, text in enumerate(client.puzzle_page(year, day).parts, start=1):
            files[folder / f'Puzzle_{number}.md'] = text
    if not (folder / 'input.txt').exists():
        files[folder / 'input.txt'] = client.input(year, day)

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
