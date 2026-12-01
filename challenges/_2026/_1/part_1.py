from challenges._2026._1.input_parse import parse_input
import numpy as np
from math import prod


def solve(data):
    # data is the result of parse_input.
    # Your solution for AOC 2026 day 1 part 1 goes here

#     counts = {}
#
#     for elem in data:
#         if elem in counts:
#             counts[elem] += 1
#         else:
#             counts[elem] = 1
#
#     counts = {k: v for k, v in sorted(counts.items(), key=lambda item: item[1])}
#
#     return prod(list(counts.keys())[-3:])

    values, counts = np.unique(data, return_counts=True)
    top_three = values[np.argsort(counts, kind="stable")[-3:]]
    return prod(top_three.tolist())
