import math

from challenges._2025._11.input_parse import parse_input


class Device:
	def __init__(self, name: str, level: int):
		self.name: str = name
		self.level: int = level
		self.neighbours: list[str] = []

	def __str__(self):
		return f'Knot at level {self.level}: {self.predecessors} -> {self.name} -> {self.neighbours}'

def main(data):
	data = parse_input(data)
	# Your challenges for AOC 2025 day 11 part 1 goes here

	# # Build Graph
	# knots: dict[str, Device] = {}
	# for idr, row in enumerate(data):
	#
	# 	if row[0] not in knots:
	# 		knots[row[0]] = Device(row[0], idr)
	#
	# 	for elem in row[1:]:
	#
	# 		if elem not in knots:
	# 			knots[elem] = Device(elem, idr)
	#
	# 		knots[row[0]].neighbours.append(elem)
	#
	# knots['out'].level = len(knots)
	#
	# # find subgraph length
	# if knots['dac'].level > knots['fft'].level:
	# 	targets = ['svr', 'fft', 'dac', 'out']
	# else:
	# 	targets = ['svr', 'dac', 'fft', 'out']
	#
	# number_paths = [0, 0, 0]
	#
	# print(targets)
	#
	# for target_id in range(len(targets) -1):
	#
	# 	start = targets[target_id]
	# 	target = targets[target_id+1]
	# 	print(f'{start}, level {knots[start].level} -> {target}, level {knots[target].level}')
	#
	# 	paths = [start]
	#
	# 	while len(paths) > 0:
	# 		next_paths = []
	#
	# 		for knot_elem in paths:
	#
	# 			if not knots[knot_elem].level > knots[target].level:
	#
	# 				if knot_elem == target:
	# 					number_paths[target_id] += 1
	# 				else:
	# 					for next_elem in knots[knot_elem].neighbours:
	# 						next_paths.append(next_elem)
	#
	# 		paths = next_paths.copy()
	#
	#
	#
	# print(number_paths)
	# return math.prod(number_paths)
	return 1
