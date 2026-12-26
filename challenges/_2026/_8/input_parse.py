from aoc import debug


def parse_input(data: str):
    ret = [line.split(': ')[1] for line in data.strip().split('\n')]
    return [ret[0], int(ret[1]), int(ret[2])]
