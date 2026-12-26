from aoc import debug, testdata


def solve(data):
    # data is the result of parse_input in input_parse.py.
    # Your solution for AOC 2026 day 8 part 1 goes here

    seed = data[0]
    round = 1

    while len(seed) < data[1] + data[2]:
        seed = seed + seed[round-1:round-1+round][::-1]
        round += 1

    return seed[data[1]-1: data[1] + data[2]-1]
