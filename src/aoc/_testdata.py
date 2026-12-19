"""Tells a solution whether it runs on the example. Use it with: from aoc import testdata"""


class TestdataFlag:
    """True only while "aoc run --test" runs the example. Always False for the real input, submit and bench."""

    def __init__(self):
        self.enabled = False

    def __bool__(self):
        return self.enabled

    def __repr__(self):
        return f'testdata({self.enabled})'


testdata = TestdataFlag()
