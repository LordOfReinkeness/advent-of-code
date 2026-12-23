"""Code for both parts. Import it in a part with: from .shared import ..."""
from aoc import debug, testdata
import numpy as np


location_strings: dict[str, str] = {}
locations: dict[str, 'Spot'] = {}

class Spot:

    def __init__(self, id: str) -> None:
        self.id = id.split(' is ')[0]
        self.location = np.array([-1, -1])

    def add_location(self):

        instructions = location_strings[self.id].split(' ')

        # at x,y
        if len(instructions) == 2:
            self.location = np.array([int(coord) for coord in instructions[1].split(',')])

        # is a,b from C
        elif len(instructions) == 3:
            if instructions[2] not in locations or locations[instructions[2]].location == np.array([-1, -1]):
                locations[instructions[2]] = Spot(instructions[2])
                locations[instructions[2]].add_location()

            self.location = locations[instructions[2]].location + np.array([int(p) for p in instructions[0].split(',')])

        # between X and Y
        else:
            for parent in [instructions[1], instructions[3]]:
                if parent not in locations or locations[parent].location == np.array([-1, -1]):
                    locations[parent] = Spot(parent)
                    locations[parent].add_location()


            self.location = locations[instructions[1]].location + ((locations[instructions[3]].location - locations[instructions[1]].location) // 2)
