import numpy as np

from challenges._2026._3.input_parse import parse_input
from aoc import debug
from utils import grid

rotation_90 = np.array([[0,1],[-1, 0]])

def solve(data):
    # data is the result of parse_input.
    # Your solution for AOC 2026 day 3 part 1 goes here
    out = 0

    if debug:
        grid.print_2d_matrix(data)

    for y, line in enumerate(data):
        for x, cell in enumerate(line):

            if cell == '#':
                start = np.array([y, x])

                for next_tree_loc, next_tree in enumerate(line[x+1:]):

                    if next_tree == '#':
                        points = []

                        location = start.copy()
                        next_vec = np.array([y, x + next_tree_loc + 1]) - start

                        try:
                            for i in range(4):
                                points.append(data[location[0]][location[1]])
                                location += next_vec
                                if np.any(location < 0):
                                    raise IndexError
                                next_vec = rotation_90.dot(next_vec)
                        except IndexError:
                            if debug:
                                print('invalid index')
                            continue

                        if len(set(points)) == 1:
                            out += 1


    return out
