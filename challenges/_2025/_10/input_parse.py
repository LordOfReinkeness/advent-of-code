def parse_input(data: str):
	return [
		[
			line.split(' ')[0][1:-1],
			[[int(x) for x in elem[1:-1].split(',')] for elem in line.split(' ')[1:-1]],
			[int(elem) for elem in line.split(' ')[-1][1:-1].split(',')]
		]
		for line in data.strip().split('\n')]