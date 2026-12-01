def parse_input(data: str):
	data = [line.split(' ') for line in data.strip().split('\n')]

	for idx in range(len(data)):
		data[idx][0] = data[idx][0][:-1]

	return data