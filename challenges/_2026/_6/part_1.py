from challenges._2026._6.input_parse import parse_input
from aoc import debug


class Node:
    def __init__(self, id):
        self.id = id
        self.amount_neighbours = 0
        self.neighbours = []
        self.placed = False

    def __lt__(self, other: Node):
        if self.amount_neighbours == other.amount_neighbours: return self.id < other.id
        else: return self.amount_neighbours < other.amount_neighbours

    def __str__(self) -> str:
       # return f'{self.id}: {self.amount_neighbours}n'
       return str(self.id)

    def add_neighbour(self, neighbour: Node):
        self.amount_neighbours += 1
        self.neighbours.append(neighbour)


def solve(data):
    # data is the result of parse_input.
    # Your solution for AOC 2026 day 6 part 1 goes here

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
    center_coordinate = int((side_length-1)/2)

    field = [[0] * (center_coordinate + 1) for _ in range(center_coordinate + 1)]

    for node in nodes:
        if node.amount_neighbours == 2:
            field[0][0] = node
            field[0][0].placed = True
            break

    # fill to the right (find the first neighbor of the current node with two neighbours that is not self)
    for x in range(center_coordinate):

        for next_node in field[0][x].neighbours:
            if next_node.amount_neighbours == 3 and next_node != field[0][x-1]:
                field[0][x+1] = next_node
                next_node.placed = True
                break

    # fill down
    for y in range(center_coordinate):

        for next_node in field[y][0].neighbours:
            if next_node.amount_neighbours == 3 and next_node != field[y-1][0] and next_node.placed != True:

                field[y+1][0] = next_node
                break

    # find a node that has matching neighbors with the one at coordinates [-1, -1]
    for y in range(1, center_coordinate + 1):
        for x in range(center_coordinate):
            field[y][x+1] = list(set(field[y][x].neighbours).intersection(set(field[y-1][x+1].neighbours)).difference({field[y-1][x]}))[0]

    return field[-1][-1].id
