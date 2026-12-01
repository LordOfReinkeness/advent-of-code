import copy

from challenges._2025._10.input_parse import parse_input


class BinaryKnot:
	def __init__(self, value: int):
		self.value: int = value
		self.neighbours = {}

	def __int__(self):
		return self.value

	def join(self, vert: int, neighbour):
		if vert in self.neighbours:
			return self.neighbours[vert]

		neighbour = BinaryKnot(self.value ^ vert)
		self.neighbours[vert] = neighbour
		return neighbour


def get_final_state(state: str):
	return int('0b' + ''.join(['0' if p == '.' else '1' for p in list(state)]), 2)


def get_edge(fields, l):
	path = ['0' for _ in range(l)]

	for elem in fields:
		path[elem] = '1'

	return int('0b' + ''.join(path), 2)


def print_bin(value: int, n: int):
	print(f'{value:0{n}b}')


def get_shortest_path(elem):
	
	binary_length: int = len(elem[0])

	knots: dict[int, BinaryKnot] = {0: BinaryKnot(0)}
	vertices: list[int] = [get_edge(v, binary_length) for v in elem[1]]

	target: int = get_final_state(elem[0])

	# as long as there is no path
	shortest_path = 0
	
	while True:
		shortest_path += 1

		# for every knot and vertice
		for knot in copy.deepcopy(knots):
			for vertice in vertices:

				neighbour: int = knot ^ vertice

				if neighbour == target:
					return shortest_path

				if not neighbour in knots:
					knots[neighbour] = BinaryKnot(neighbour)

				knots[knot].join(vertice, knots[neighbour])
				knots[neighbour].join(vertice, knots[knot])
	
def main(data):
	data = parse_input(data)
	# Your challenges for AOC 2025 day 10 part 1 goes here
	
	out = 0

	for elem in data:
		out += get_shortest_path(elem)
		
	return out
		
