from challenges._2026._4.input_parse import parse_input
from aoc import debug

letters = ['r', 'v', 'b', 'g', 'y', 'o']

def solves_char(code: str, pattern: str) -> bool:

    pos_in_pattern: int = 0
    for char in code:
        if char == pattern[pos_in_pattern] or char == '?':
            pos_in_pattern = (pos_in_pattern + 1) % len(pattern)
        else:
            return False

    return True

def solve(data):
    # data is the result of parse_input.
    # Your solution for AOC 2026 day 4 part 1 goes here

    out = 0
    for code in data:

        shortest_solution = 0
        possibilities = ['']
        solution = ''

        while shortest_solution < len(code):

            new_possibilities = []

            for elem in possibilities:

                if code[shortest_solution] == '?':
                    for letter in letters:
                        new_possibilities.append(elem + letter)
                else:
                    new_possibilities.append(elem + code[shortest_solution])

            shortest_solution += 1
            found_sol = False

            for elem in new_possibilities:

                if solves_char(code, elem):
                    found_sol = True
                    solution = elem
                    break

            if found_sol:
                break
            else:
                possibilities = new_possibilities.copy()


        if debug:
            print(f'Found solution {solution} with length {shortest_solution} for {code}')

        out += shortest_solution

    return out
