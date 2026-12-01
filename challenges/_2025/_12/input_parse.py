def parse_input(data: str):
	elems = [[list(i) for i in line.split('\n')[1:]] for line in data.strip().split('\n\n')[:-1]]
	packagings = [line for line in data.strip().split('\n\n')[:-1]]

	for elem in elems:
		print(elem)