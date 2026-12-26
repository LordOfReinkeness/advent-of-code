"""Code for both parts. Import it in a part with: from .shared import ..."""
import sys
import time

from colorama import Fore, Style, init


def animate_frames(frames):
    init()

    color_map = {
        '|': Fore.RED,
        '^': Fore.GREEN,
        'S': Fore.YELLOW,
        1: Fore.RED,
        2: Fore.RED,
        3: Fore.RED,
        4: Fore.RED,
        5: Fore.RED,
        6: Fore.RED,
        7: Fore.RED,
        8: Fore.RED,
        9: Fore.RED
    }

    height = len(frames[0])

    for i, frame in enumerate(frames):
        if i > 0:
            time.sleep(0.2)
            print(f"\033[{height}A", end="")

        for row in frame:
            line = ""
            for char in row:
                color = color_map.get(char, "")
                reset = Style.RESET_ALL if color else ""
                line += f"{color}{char}{reset}"
            print(line)


class FrameAnimator:
    def __init__(self, base_array):
        init()
        self.base_array = base_array
        self.height = len(base_array)
        self.first_frame = True
        self.color_map = {
            '|': Fore.RED,
            '^': Fore.GREEN,
            'S': Fore.YELLOW
        }

    def show_frame(self, pipe_positions):
        if not self.first_frame:
            sys.stdout.write(f"\033[{self.height + 1}F")
            sys.stdout.flush()

        pipe_set = {(y, x) for y, x in pipe_positions}

        for y, row in enumerate(self.base_array):
            line = ""
            for x, char in enumerate(row):
                if (y, x) in pipe_set:
                    char = '|'
                color = self.color_map.get(char, "")
                reset = Style.RESET_ALL if color else ""
                line += f"{color}{char}{reset}"
            sys.stdout.write(f"\033[2K{line}\n")

        sys.stdout.write("\033[2K")
        sys.stdout.flush()
        time.sleep(0.1)
        self.first_frame = False
