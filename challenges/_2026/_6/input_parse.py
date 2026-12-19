from aoc import debug


def parse_input(data: str):
    return [
        [
            int(line.split('-')[0]),
            [int(elem) for elem in line.split('-')[1].split(',')]
        ]
        for line in data.strip().split('\n')
    ]
