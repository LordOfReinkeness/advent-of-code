from challenges._2026._5.input_parse import parse_input
from aoc import debug

def get_next_numbers(value, operations):

    numbers = []

    for op in operations:
        if op == 'oct':
            new_val = int(str(oct(value))[2:])
        elif op == 'bksp':
            if value < 10:
                new_val = 0
            else:
                new_val = int(str(value)[:-1])
        elif '->' in op:
            new_val = int(str(value).replace(str(op[0]), str(op[-1])))

        elif op[0] == '*':
            new_val = value * int(op[-1])

        elif op[0] == '/':
            new_val = int(value / int(op[-1]))
        else:
            new_val = int(str(value) + op)

        numbers.append(new_val)

    return numbers


def solve(data):
    # data is the result of parse_input.
    # Your solution for AOC 2026 day 5 part 2 goes here
    possible_combinations = [0]
    previous_length = 0

    rounds = 0

    while len(possible_combinations) > previous_length:

        previous_length = len(possible_combinations)

        if debug:
            rounds += 1

        for combination in possible_combinations.copy():

            new_combinations = list(set(get_next_numbers(combination, data)))

            for new_combination in new_combinations:
                if new_combination not in possible_combinations and len(str(new_combination)) <= 4:
                    possible_combinations.append(new_combination)

        if debug:
            print(f'On round {rounds}: added {len(possible_combinations) - previous_length}')

    return sum(possible_combinations)
