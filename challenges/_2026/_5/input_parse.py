from aoc import debug


def parse_input(data: str):
    return [line[1:-1] for line in data.strip().split(' ')]
