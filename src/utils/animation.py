import sys
import time

from colorama import Fore, just_fix_windows_console

from utils.grid import print_2d_matrix


class GridDiff:
    """Prints a 2D grid on every show() call and colors the cells that changed since the last call.

    rules: list of dicts {value: color} or functions (value, prev, pos) -> color or None.
           The first rule that returns a color wins. prev is None on the first call.
    diff_color: added on top of the rule color for changed cells, None turns it off.
                A Fore.* color replaces the rule color, a Back.* color keeps it visible.
    in_place: redraw over the previous output instead of printing below it.
    """

    def __init__(self, diff_color=Fore.RED, rules=None, sep="", align="left", box=False,
                 in_place=False, delay=0.0):
        just_fix_windows_console()
        self.diff_color = diff_color
        self.rules = [self._as_rule(rule) for rule in rules or []]
        self.sep = sep
        self.align = align
        self.box = box
        self.in_place = in_place
        self.delay = delay
        self.prev = None
        self.changes = set()
        self._height = 0

    @staticmethod
    def _as_rule(rule):
        if isinstance(rule, dict):
            return lambda value, prev, pos: rule.get(value)
        return rule

    def _prev_value(self, r, c):
        if self.prev is None or r >= len(self.prev) or c >= len(self.prev[r]):
            return None
        return self.prev[r][c]

    def _diff(self, grid):
        if self.prev is None:
            return set()
        changes = set()
        for r, row in enumerate(grid):
            for c, value in enumerate(row):
                in_prev = r < len(self.prev) and c < len(self.prev[r])
                if not in_prev or self.prev[r][c] != value:
                    changes.add((r, c))
        return changes

    def _style(self, r, c, value):
        prev = self._prev_value(r, c)
        color = None
        for rule in self.rules:
            color = rule(value, prev, (r, c))
            if color:
                break
        if (r, c) in self.changes and self.diff_color:
            color = (color or "") + self.diff_color
        return color

    def show(self, grid, label=None):
        grid = [list(row) for row in grid]
        self.changes = self._diff(grid)

        if self.in_place and self._height:
            sys.stdout.write(f"\033[{self._height}F\033[J")
        if label is not None:
            print(label)
        print_2d_matrix(grid, sep=self.sep, align=self.align, box=self.box, style=self._style)
        sys.stdout.flush()

        self._height = len(grid) * (2 if self.box else 1) + (1 if self.box else 0) + (label is not None)
        self.prev = grid
        if self.delay:
            time.sleep(self.delay)

    def reset(self):
        self.prev = None
        self.changes = set()
        self._height = 0
