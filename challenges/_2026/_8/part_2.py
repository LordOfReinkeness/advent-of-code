from aoc import debug, testdata
from decimal import *

def origin(source: int, seed: str) -> str:
    if source < len(seed): return seed[source]

    getcontext().prec = 28

    float_origin = Decimal(-1/2) + (Decimal(1/4) + Decimal(2*(source - len(seed)))).sqrt()
    int_origin = int(float_origin)
    float_remainder = (source - len(seed)) - int_origin * (int_origin + 1) // 2

    if debug:
        print(f'{source} originates from {float_origin} that is 2*{int_origin} - {float_remainder}')

    return origin(2 * int_origin - float_remainder, seed)

def solve(data):
    # data is the result of parse_input in input_parse.py.
    # Your solution for AOC 2026 day 8 part 2 goes here

    target_matrix = range(100000000000000 + data[1] - 1, 100000000000000 + data[1] - 1 + data[2])
    password = ''.join([origin(elem, data[0]) for elem in target_matrix])

    return password
