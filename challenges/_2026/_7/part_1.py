from aoc import debug, testdata
from challenges._2026._7.shared import Spot, location_strings, locations


def solve(data):
    # data is the result of parse_input in input_parse.py.
    # Your solution for AOC 2026 day 7 part 1 goes here

    parsed_lines = {}
    for line in [line for line in data.strip().split('\n')]:
        parsed_lines[line.split(' is ')[0]] = line.split(' is ')[1]

    for line in parsed_lines:
        location_strings[line] = data[line]

    locations['SHOVEL'] = Spot('SHOVEL')
    locations['SHOVEL'].add_location()

    return str(locations['SHOVEL'].location.tolist())[1:-1].replace(' ', '')
