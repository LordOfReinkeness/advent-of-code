from challenges._2025._11.input_parse import parse_input


class Device:
	def __init__(self, name: str):
		self.name: str = name
		self.neighbours: list[str] = []

	def __str__(self):
		return f'Knot {self.name} with Neighbours {self.neighbours}'

def main(data):
	data = parse_input(data)
	# Your challenges for AOC 2025 day 11 part 1 goes here
	knots: dict[str, Device] = {}

	for row in data:
		if row[0] not in knots:
			knots[row[0]] = Device(row[0])

		for elem in row[1:]:

			if elem not in knots:
				knots[elem] = Device(elem)

			knots[row[0]].neighbours.append(elem)

	paths = ['you']
	out = 0

	while len(paths) > 0:

		next_paths = []

		for elem in paths:

			if elem == 'out':
				out += 1
			else:
				for next_elem in knots[elem].neighbours:
					next_paths.append(next_elem)

		paths = next_paths.copy()

	return out
