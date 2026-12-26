import numpy as np
from colorama import Style

offsets_3x3 = [
    [[-1, -1], [-1, 0], [-1, 1]],
    [[0, -1], [0, 0], [0, 1]],
    [[1, -1], [1, 0], [1, 1]]
]

np_offsets_3x3 = np.array(offsets_3x3)


def print_2d_matrix(matrix, sep=" ", align="left", box=False, style=None):
    """style: optional function (r, c, value) -> colorama code or None, applied after padding."""
    raw = [list(row) for row in matrix]
    rows = [[str(cell) for cell in row] for row in raw]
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

    if style:
        for r, row in enumerate(cells):
            for c, cell in enumerate(row):
                value = raw[r][c] if c < len(raw[r]) else None
                color = style(r, c, value)
                if color:
                    row[c] = f"{color}{cell}{Style.RESET_ALL}"

    if box:
        border = "+" + "+".join("-" * (w + 2) for w in widths) + "+"
        print(border)
        for row in cells:
            print("| " + " | ".join(row) + " |")
            print(border)
    else:
        for row in cells:
            print(sep.join(row))