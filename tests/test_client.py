import pytest

from aoc.client import AuthError, Client, ClientError, ReplyKind, parse_puzzle_page, parse_reply

LOGIN = '<a href="/2025/auth/login">[Log In]</a>'
PART_1 = '<article class="day-desc"><h2>--- Day 1: Example ---</h2><p>Count <em>things</em>.</p></article>'
PART_2 = '<article class="day-desc"><h2>--- Part Two ---</h2><p>Count more.</p></article>'


def answer(value):
    return f'<p>Your puzzle answer was <code>{value}</code>.</p>'


def reply(text):
    return f'<html><main><article><p>{text}</p></article></main></html>'


def test_page_with_one_part():
    page = parse_puzzle_page(PART_1)

    assert len(page.parts) == 1
    assert '--- Day 1: Example ---' in page.parts[0]
    assert page.answers == []
    assert page.logged_in


def test_page_with_both_parts_solved():
    page = parse_puzzle_page(PART_1 + answer(42) + PART_2 + answer('64,29'))

    assert len(page.parts) == 2
    assert 'Count more.' in page.parts[1]
    assert page.answers == ['42', '64,29']


def test_logged_out_page_is_detected():
    assert not parse_puzzle_page(LOGIN + PART_1).logged_in


def test_page_without_puzzle_is_refused():
    with pytest.raises(ClientError):
        parse_puzzle_page('<main>Something else</main>')


@pytest.mark.parametrize('text, kind, wait', [
    ("That's the right answer! You got a star.", ReplyKind.CORRECT, None),
    ("That's not the right answer; your answer is too low. "
     'Please wait one minute before trying again.', ReplyKind.TOO_LOW, 'one minute'),
    ("That's not the right answer; your answer is too high. "
     'Please wait 5 minutes before trying again.', ReplyKind.TOO_HIGH, '5 minutes'),
    ("That's not the right answer.", ReplyKind.WRONG, None),
    ("That&#39;s not the right answer; your answer is too <em>low</em>.", ReplyKind.TOO_LOW, None),
    ('You gave an answer too recently; you have to wait. You have 4m 32s left to wait.',
     ReplyKind.COOLDOWN, '4m 32s'),
    ("You don't seem to be solving the right level. Did you already complete it?",
     ReplyKind.WRONG_LEVEL, None),
    ('Something new', ReplyKind.UNKNOWN, None),
])
def test_replies(text, kind, wait):
    parsed = parse_reply(reply(text))

    assert parsed.kind is kind
    assert parsed.wait == wait


def test_logged_out_reply_is_an_auth_error():
    with pytest.raises(AuthError):
        parse_reply(LOGIN + reply('To play, please identify yourself'))


@pytest.mark.parametrize('cookie', [None, ''])
def test_missing_cookie_is_refused(cookie):
    with pytest.raises(AuthError):
        Client(cookie)


class FakeResponse:
    def __init__(self, status_code, text=''):
        self.status_code = status_code
        self.text = text
        self.ok = status_code < 400


@pytest.mark.parametrize('response, error', [
    (FakeResponse(400), AuthError),
    (FakeResponse(200, 'Puzzle inputs differ by user.  Please log in.'), AuthError),
    (FakeResponse(404), ClientError),
    (FakeResponse(500), ClientError),
])
def test_bad_input_responses_are_refused(monkeypatch, response, error):
    client = Client('secret')
    monkeypatch.setattr(client._session, 'request', lambda *args, **kwargs: response)

    with pytest.raises(error):
        client.input(2025, 1)


def test_requests_have_a_timeout_and_user_agent(monkeypatch):
    client = Client('secret')
    seen = {}

    def request(method, url, **kwargs):
        seen.update(kwargs, method=method, url=url)
        return FakeResponse(200, 'data')

    monkeypatch.setattr(client._session, 'request', request)

    assert client.input(2025, 1) == 'data'
    assert seen['timeout']
    assert 'github.com' in client._session.headers['User-Agent']
