from challenges._2026._5.input_parse import parse_input
from aoc import debug

class Node:
    def __init__(self, value, operations, depth = 0):
        self.depth = depth
        self.value = value
        self.children = []

        if depth < 3:
            for op in operations:
                if op == 'oct':
                    try:
                        self.children.append(
                            Node(int(str(oct(value))[2:])
                                 , operations, depth + 1)
                        )
                    except ValueError:
                        print(f'Failed to convert {self.value} to octal: depth {self.depth}, operation {op}')
                        exit(0)

                elif op == 'bksp':
                    if value < 10:
                        self.children.append(
                            Node(0, operations, depth + 1)
                        )
                    else:
                        self.children.append(
                            Node(int(str(value)[:-1]), operations, depth + 1)
                        )
                elif '->' in op:
                    self.children.append(
                        Node(
                            int(str(value).replace(str(op[0]), str(op[-1])))
                            , operations, depth + 1)
                    )
                elif op[0]=='*':
                    self.children.append(
                        Node(
                            value * int(op[-1])
                            , operations, depth + 1)
                    )
                elif op[0] == '/':
                    self.children.append(
                        Node(
                            int(value / int(op[-1]))
                        , operations, depth + 1)
                    )
                else:
                    self.children.append(
                        Node(
                            int(str(value) + op)
                        , operations, depth + 1)
                    )

    def get_values(self):

        if self.depth == 3:
            return {self.value}
        else:
            ret = set()
            for child in self.children:
                ret.update(child.get_values())

            return ret


def solve(data):
    # data is the result of parse_input.
    # Your solution for AOC 2026 day 5 part 1 goes here

    parent = Node(0, data)

    return sum(list(parent.get_values()))
