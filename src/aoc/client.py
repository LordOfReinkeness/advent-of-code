"""Talks to adventofcode.com. Knows nothing about local files."""
import html
import re
from dataclasses import dataclass
from enum import StrEnum

import markdownify
import requests

from aoc.errors import AocError

BASE_URL = 'https://adventofcode.com'
USER_AGENT = 'github.com/LordOfReinkeness/advent-of-code'
TIMEOUT = 15


class ClientError(AocError):
    pass


class AuthError(ClientError):
    pass


class ReplyKind(StrEnum):
    CORRECT = 'correct'
    TOO_LOW = 'too_low'
    TOO_HIGH = 'too_high'
    WRONG = 'wrong'
    COOLDOWN = 'cooldown'
    WRONG_LEVEL = 'wrong_level'
    UNKNOWN = 'unknown'


@dataclass(frozen=True)
class Reply:
    kind: ReplyKind
    text: str
    wait: str | None = None


@dataclass(frozen=True)
class PuzzlePage:
    parts: list[str]    # Markdown of each visible part
    answers: list[str]  # accepted answers, in order of the parts
    logged_in: bool


def parse_puzzle_page(page: str) -> PuzzlePage:
    articles = re.findall(r'<article class="day-desc">(.*?)</article>', page, re.DOTALL)
    if not articles:
        raise ClientError('The page from AoC contains no puzzle')
    answers = re.findall(r'Your puzzle answer was <code>(.*?)</code>', page, re.DOTALL)
    return PuzzlePage(
        parts=[markdownify.markdownify(article).strip() + '\n' for article in articles],
        answers=[html.unescape(answer) for answer in answers],
        logged_in='/auth/login' not in page,
    )


def parse_reply(page: str) -> Reply:
    match = re.search(r'<main>(.*?)</main>', page, re.DOTALL)
    text = markdownify.markdownify(match.group(1) if match else page).strip()
    plain = html.unescape(re.sub(r'<[^>]+>', '', match.group(1) if match else page))

    wait = re.search(r'You have (.+?) left to wait', plain)
    wait = wait or re.search(r'[Pp]lease wait (.+?) before trying again', plain)
    wait = wait.group(1) if wait else None

    if "That's the right answer" in plain:
        kind = ReplyKind.CORRECT
    elif "That's not the right answer" in plain:
        if 'your answer is too low' in plain:
            kind = ReplyKind.TOO_LOW
        elif 'your answer is too high' in plain:
            kind = ReplyKind.TOO_HIGH
        else:
            kind = ReplyKind.WRONG
    elif 'You gave an answer too recently' in plain:
        kind = ReplyKind.COOLDOWN
    elif "You don't seem to be solving the right level" in plain:
        kind = ReplyKind.WRONG_LEVEL
    elif '/auth/login' in page:
        raise AuthError('AoC did not accept the session cookie: update SESSION_COOKIE in .env')
    else:
        kind = ReplyKind.UNKNOWN
    return Reply(kind, text, wait)


class Client:
    def __init__(self, session_cookie: str | None):
        if not session_cookie:
            raise AuthError('SESSION_COOKIE is missing: add it to .env in the project root')
        self._session = requests.Session()
        self._session.headers['User-Agent'] = USER_AGENT
        self._session.cookies.set('session', session_cookie, domain='adventofcode.com')

    def puzzle_page(self, year: int, day: int) -> PuzzlePage:
        return parse_puzzle_page(self._request('GET', f'/{year}/day/{day}').text)

    def input(self, year: int, day: int) -> str:
        text = self._request('GET', f'/{year}/day/{day}/input').text
        if text.startswith('Puzzle inputs differ by user'):
            raise AuthError('AoC did not accept the session cookie: update SESSION_COOKIE in .env')
        return text

    def submit(self, year: int, day: int, part: int, answer: str) -> Reply:
        data = {'level': str(part), 'answer': answer}
        return parse_reply(self._request('POST', f'/{year}/day/{day}/answer', data=data).text)

    def _request(self, method: str, path: str, **kwargs) -> requests.Response:
        try:
            response = self._session.request(method, BASE_URL + path, timeout=TIMEOUT, **kwargs)
        except requests.RequestException as error:
            raise ClientError(f'Could not reach AoC: {error}') from error

        if response.status_code == 400 and path.endswith('/input'):
            raise AuthError('AoC did not accept the session cookie: update SESSION_COOKIE in .env')
        if response.status_code == 404:
            raise ClientError(f'AoC has no page {path}: is the puzzle unlocked?')
        if not response.ok:
            raise ClientError(f'AoC answered {path} with status {response.status_code}')
        return response
