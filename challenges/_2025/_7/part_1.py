import copy
from aoc import debug
from utils.animation import animate_frames

from challenges._2025._7.input_parse import parse_input

def main(data):
    data = parse_input(data)

    out = 0
    store = [copy.deepcopy(data)] if debug else []

    for idy, line in enumerate(data[:-1]):

        for idx, elem in enumerate(line):
            if elem == 'S':
                data[idy+1][idx] = '|'
                break
            elif elem == '^' and data[idy-1][idx] == '|':
                data[idy + 1][idx - 1] = '|'
                data[idy + 1][idx + 1] = '|'

                out += 1
            elif elem == '|' and data[idy + 1][idx] != '^':
                data[idy + 1][idx] = '|'

        if debug:
            store.append(copy.deepcopy(data))

    if debug:
        animate_frames(store)

    return out
