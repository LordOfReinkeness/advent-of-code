from challenges._2025._5.input_parse import parse_input
from .shared import join_id_ranges

def main(data):
    ranges, ingredients = parse_input(data)

    joined_non_spoiled_ranges = join_id_ranges(ranges)

    out = 0
    for ingredient in ingredients:
        for joined_non_spoiled_range in joined_non_spoiled_ranges:
            if joined_non_spoiled_range.contains(ingredient):
                out += 1
                break

    return out