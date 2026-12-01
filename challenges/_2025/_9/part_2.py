import numpy as np
import matplotlib.pyplot as plt

from challenges._2025._9.input_parse import parse_input

def orientation(a, b, x):
    return np.cross(b - a, x - a)

def side_valid(data, a, b):
    """
    # For every line in the Polygon check:
    # 0. lines are the same -> valid
    # 1. No Intersection -> valid
    # 2. if collinear: ab in xy
    """

    for id_elem in range(len(data)):
        print(f'\t\tLine {id_elem}/{len(data)}')
        x, y = data[id_elem], data[(id_elem + 1) % len(data)]

        # The lines are the same
        if ((x == a).all() or (x == b).all()) and ((y == a).all() or (y == b).all()):
            return True

        # The lines share a point
        elif ((x == a).all() or (x == b).all()) or ((y == a).all() or (y == b).all()):
            return False

        xya = orientation(x, y, a)
        xyb = orientation(x, y, b)
        abx = orientation(a, b, x)
        aby = orientation(a, b, y)


        if 0 in [xya, xyb, abx, aby]:

        # invalid: intersection
        if xya * xyb < 0 and abx * aby < 0:
            return False

        # zeroes in map
        else:
            # lines are different but have the same direction
            if {xya, xyb, abx, aby} == {0}:
                pass

            # todo other conditions

def main(data):
    data = parse_input(data)
    # Your challenge for AOC 2025 day 9 part 2 goes here
    out = 0

    # For every rectangle
    # for idy, p1 in enumerate(data):
    #     for idx, p2 in enumerate(data):
    #         if idx > idy:
    #
    #             # calculate rectangle Points and sides
    #             a = [min(p1[0], p2[0]), min(p1[1], p2[1])]
    #             b = [max(p1[0], p2[0]), min(p1[1], p2[1])]
    #             c = [min(p1[0], p2[0]), max(p1[1], p2[1])]
    #             d = [max(p1[0], p2[0]), max(p1[1], p2[1])]
    #             g = np.array([[a,b], [a,c], [b,d], [c, d]])
    #
    #             for a, b in g:
    #                 if not side_valid(data, a, b):
    #                     break




    return out
