import numpy as np

offsets_3x3 = [
    [[-1, -1], [-1, 0], [-1, 1]],
    [[0, -1], [0, 0], [0, 1]],
    [[1, -1], [1, 0], [1, 1]]
]

np_offsets_3x3 = np.array(offsets_3x3)


def print_2d_matrix(matrix, sep=" ", align="left", box=False):
    rows = [[str(cell) for cell in row] for row in matrix]
    if not rows:
        return

    n_cols = max(len(row) for row in rows)
    rows = [row + [""] * (n_cols - len(row)) for row in rows]
    widths = [max(len(row[i]) for row in rows) for i in range(n_cols)]

    flags = {"left": "<", "right": ">", "center": "^"}
    if align not in flags:
        raise ValueError(f"align must be one of {list(flags)}")
    flag = flags[align]

    cells = [[f"{c:{flag}{w}}" for c, w in zip(row, widths)] for row in rows]

    if box:
        border = "+" + "+".join("-" * (w + 2) for w in widths) + "+"
        print(border)
        for row in cells:
            print("| " + " | ".join(row) + " |")
            print(border)
    else:
        for row in cells:
            print(sep.join(row))