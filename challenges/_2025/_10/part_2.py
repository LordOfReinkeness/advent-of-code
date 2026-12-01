import numpy as np

from challenges._2025._10.input_parse import parse_input

def get_transformation_matrix(vector_literals, vector_length):

	out = []

	for vector_literal in vector_literals:
		row = np.zeros(vector_length, dtype=int).tolist()

		for elem in vector_literal:
			row[elem] = 1

		out.append(row)

	return np.array(out).T



def main(data):
	data = parse_input(data)
	# Your challenges for AOC 2025 day 10 part 1 goes here

	out = 0

	for idy, elem in enumerate(data):
		get_transformation_matrix(elem[1], len(elem[2]))



	return out
