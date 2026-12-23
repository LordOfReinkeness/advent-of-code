import numpy as np
from aoc import debug, testdata


def solve(data):
    # data is the result of parse_input in input_parse.py.
    # Your solution for AOC 2026 day 7 part 2 goes here

    names: set = set()
    possible_coords: set = set()

    for line in data:

        commands = line.split(' ')

        if len(commands) == 4:
            possible_coords = set(commands[0])
        elif len(commands) == 5:
            possible_coords = set([commands[0], commands[4]])
        else:
            possible_coords = set((commands[0], commands[3], commands[5]))

        names = names | possible_coords

    names_list: list[str] = list(names)
    names_list.sort()

    idx = {name: i for i, name in enumerate(names_list)}

    A = np.zeros((len(data), len(names_list)))   # float by default
    b = np.zeros((len(data), 2))                 # x and y side by side

    for row, line in enumerate(data):
          commands = line.split(' ')

          # at x,y
          if len(commands) == 4:
              A[row, idx[commands[0]]] = 1
              b[row] = [int(i) for i in commands[3].split(',')]

          # is a,b from C
          elif len(commands) == 5:
              A[row, idx[commands[0]]] = 1
              A[row, idx[commands[4]]] = -1
              b[row] = [int(i) for i in commands[2].split(',')]

          # between X and Y
          else:
              A[row, idx[commands[0]]] = 2
              A[row, idx[commands[3]]] = -1
              A[row, idx[commands[5]]] = -1

    result, *_ = np.linalg.lstsq(A, b, rcond=None)
    x, y = np.rint(result[idx["X"]]).astype(int)

    return f'{x},{y}'
