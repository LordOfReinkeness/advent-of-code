from challenges._2026._3.input_parse import parse_input
from aoc import debug
import numpy as np

rotation_90 = np.array([[0,1],[-1, 0]])

def solve(data):
    # data is the result of parse_input.
    # Your solution for AOC 2026 day 3 part 2 goes here

    out = 0

    for y, line in enumerate(data):
        for x, cell in enumerate(line):

            if cell == '#':
                start = np.array([y, x])

                for next_tree_line_ind in range(y, len(data)):
                    for next_tree_loc, next_tree in enumerate(data[next_tree_line_ind][x + 1:]):

                        if next_tree == '#':
                            points = []

                            location = start.copy()
                            next_vec = np.array([next_tree_line_ind, x + next_tree_loc + 1]) - start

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
