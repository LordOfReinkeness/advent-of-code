import numpy as np

offsets_3x3 = [
    [[-1, -1], [-1, 0], [-1, 1]],
    [[0, -1], [0, 0], [0, 1]],
    [[1, -1], [1, 0], [1, 1]]
]

np_offsets_3x3 = np.array(offsets_3x3)


def print_2d_matrix(matrix):

    for line in matrix:
        print(''.join(line))
