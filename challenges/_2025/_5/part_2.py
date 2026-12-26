from challenges._2025._5.input_parse import parse_input
from .shared import join_id_ranges

def main(data):
    ranges, _ = parse_input(data)

    joined_non_spoiled_ranges = join_id_ranges(ranges)
    joined_non_spoiled_ranges = [elem.get_range() for elem in joined_non_spoiled_ranges]

    out = 0
    for joined_non_spoiled_range in joined_non_spoiled_ranges:
        out += len(joined_non_spoiled_range)

    return out
