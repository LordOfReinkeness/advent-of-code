from challenges._2026._2.input_parse import parse_input
from aoc import debug

convert_table = {
        'r': 0,
        'o': 1,
        'y': 2,
        'g': 3,
        'b': 4,
        'v': 5
}

def convert(data):

    out = []
    for elem in data:
        out.append(convert_table[elem])

    return out

def solve(data):
    # data is the result of parse_input.
    # Your solution for AOC 2026 day 2 part 1 goes here

    path = 0

    data: list[int] = convert(data)
    position: int = 0
    for next_stop in data[:]:
        steps: int = next_stop - position
        if steps > 0:
            path += steps
        else:
            path += (6+steps)

        position: int = next_stop

    return path
