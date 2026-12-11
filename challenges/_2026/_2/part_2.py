from challenges._2026._2.input_parse import parse_input
from challenges._2026._2.part_1 import convert, convert_table

from aoc import debug
import numpy as np

def solve(data):
    # data is the result of parse_input.
    # Your solution for AOC 2026 day 2 part 2 goes here

    out = 0
    working_rounds = 0

    vals, counts = np.unique(data, return_counts=True)
    vals, counts = vals.tolist(), counts.tolist()

    if debug:
        print(f'{vals} with {counts}')

    for i in ['r', 'v', 'b', 'g', 'y', 'o']:
        factor = counts[vals.index(i)] if i in vals else 0
        out += factor * 6
        if factor > 0: working_rounds += 1
        if working_rounds < len(vals): out -= 1

    return out
