"""Colors for terminal output. Plain text if the output is piped or NO_COLOR is set."""
import os
import sys

CODES = {'bold': 1, 'dim': 2, 'red': 31, 'green': 32, 'yellow': 33, 'cyan': 36}
HEADER_WIDTH = 78


def paint(text: object, *styles: str, stream=None) -> str:
    """Pad the text before painting it: the color codes count as characters."""
    stream = stream or sys.stdout
    if not text or not styles or not _supports_color(stream):
        return str(text)
    codes = ';'.join(str(CODES[style]) for style in styles)
    return f'\033[{codes}m{text}\033[0m'


def header(text: str) -> str:
    return paint(f'── {text} '.ljust(HEADER_WIDTH, '─'), 'bold', 'cyan')


def _supports_color(stream) -> bool:
    return stream.isatty() and not os.getenv('NO_COLOR') and os.getenv('TERM') != 'dumb'
