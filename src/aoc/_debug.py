"""The shared debug switch. Use it in solutions with: from aoc import debug"""
import pdb
import sys


class Debug:
    """Off unless started with "aoc run --debug". Always off for submissions."""

    def __init__(self):
        self.enabled = False

    def __bool__(self):
        return self.enabled

    def print(self, *args, **kwargs):
        if self.enabled:
            print(*args, **kwargs)

    def breakpoint(self):
        if self.enabled:
            pdb.Pdb().set_trace(sys._getframe(1))  # stop in the calling code


debug = Debug()
