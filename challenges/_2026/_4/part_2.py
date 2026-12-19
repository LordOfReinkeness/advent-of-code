import numpy as np

from challenges._2026._4.input_parse import parse_input
from challenges._2026._4.part_1 import solves_char
from aoc import debug

def solve(data):
    # data is the result of parse_input.
    # Your solution for AOC 2026 day 4 part 1 goes here

    code = ''.join(data)

    for min_length in range(1, len(code)):
        mask = ['?'] * min_length
        solution_found = True

        for id_in_code, letter in enumerate(code):

            next_id_in_mask = id_in_code % len(mask)
            if mask[next_id_in_mask] == '?':
                mask[next_id_in_mask] = letter
            elif mask[next_id_in_mask] == letter or letter == '?':
                pass
            else:
                solution_found = False
                break

        if solution_found:
            return min_length

    raise ValueError("Something went wrong: no solutioin found")