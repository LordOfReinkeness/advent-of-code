import numpy as np

from challenges._2026._6.input_parse import parse_input
from aoc import debug, testdata
from challenges._2026._6.part_1 import Node
from utils.grid import print_2d_matrix
import cv2


def solve(data):
    # data is the result of parse_input.
    # Your solution for AOC 2026 day 6 part 2 goes here

    max_id: int = 0

    for line in data: max_id = max(max_id, max([line[0]] + line[1]))

    nodes: list[Node] = []

    for i in range(max_id):
        nodes.append(Node(i+1))

    for connection in data:
        for n in connection[1]:
            nodes[connection[0] - 1].add_neighbour(nodes[n - 1])
            nodes[n - 1].add_neighbour(nodes[connection[0] - 1])

    num_edges = [0] * 5

    for node in nodes:
        num_edges[node.amount_neighbours] += 1

    side_length = int(num_edges[3]/4) + 2
    center_coordinate = side_length - 1

    field = [[0] * (center_coordinate + 1) for _ in range(center_coordinate + 1)]

    for node in nodes:
        if node.amount_neighbours == 2:
            field[0][0] = node
            field[0][0].placed = True
            break

    # fill to the right (find the first neighbor of the current node with two neighbours that is not self)
    for x in range(center_coordinate):

        for next_node in field[0][x].neighbours:
            if next_node.amount_neighbours <= 3 and next_node != field[0][x-1] and next_node.placed != True:
                field[0][x+1] = next_node
                next_node.placed = True
                break

    # fill down
    for y in range(center_coordinate):

        for next_node in field[y][0].neighbours:
            if next_node.amount_neighbours <= 3 and next_node != field[y-1][0] and next_node.placed != True:

                field[y+1][0] = next_node
                next_node.placed = True
                break

    # find a node that has matching neighbors with the one at coordinates [-1, -1]
    for y in range(1, center_coordinate + 1):
        for x in range(center_coordinate):
            field[y][x+1] = list(set(field[y][x].neighbours).intersection(set(field[y-1][x+1].neighbours)).difference({field[y-1][x]}))[0]

    for y in range(len(field)):
        for x in range(len(field[y])):
            field[y][x] = field[y][x].id

    src_coordinates = [[0,0], [0,0], [0,0]]
    x_src = [0,0]
    # The example asks for light 7 and places 1, 2 and 3 elsewhere.
    if testdata:
        target_id = 7
        target_coordinates = np.array([[11,20], [10,22], [12,20]], dtype='float32')
    else:
        target_id = 2026
        target_coordinates = np.array([[47,30], [29,59], [56,35]], dtype='float32')

    for y,line in enumerate(field):
        for x, cell in enumerate(line):
            if cell in np.array([1, 2, 3]):
                src_coordinates[cell - 1] = [x, y]
            elif cell == target_id:
                x_src = np.array([x, y, 1])

    src_coordinates = np.array(src_coordinates, dtype='float32')

    A = cv2.getAffineTransform(src_coordinates, target_coordinates)

    x_trgt = (str(
        (np.rint(
            A @ x_src
        )).astype(int).tolist()
    )[1:-1]
              .replace(' ', ''))

    return x_trgt
