import pytest

from app.access import Limits, Refused, code_is_right, origin_is_allowed

SITES = "http://localhost:3000, https://example.app/"


def test_code():
    assert code_is_right(" a-long-enough-code ", "a-long-enough-code")
    assert not code_is_right("wrong", "a-long-enough-code")
    # A missing or weak code on the server locks everyone out.
    assert not code_is_right("", "")
    assert not code_is_right("short", "short")


@pytest.mark.parametrize(
    ("origin", "ok"),
    [
        ("https://example.app", True),
        ("http://localhost:3000", True),
        ("https://example.app.evil.com", False),
        ("https://evil.com/https://example.app", False),
        ("null", False),
        (None, False),
    ],
)
def test_origin(origin, ok):
    assert origin_is_allowed(origin, SITES) is ok


def test_a_page_from_this_server_is_allowed():
    assert origin_is_allowed("https://a.example", SITES, "a.example")
    assert not origin_is_allowed("https://evil.example", SITES, "a.example")


def make(**kwargs):
    now = [0.0]
    return now, Limits(clock=lambda: now[0], **kwargs)


def test_sessions_are_limited_at_once_and_per_minute():
    now, limits = make(sessions=1, starts_per_minute=2)
    limits.open_session()
    with pytest.raises(Refused):
        limits.open_session()
    limits.close_session()
    limits.open_session()
    limits.close_session()
    with pytest.raises(Refused):
        limits.open_session()
    now[0] = 60
    limits.open_session()


def test_turns_and_characters_per_minute():
    now, limits = make(turns_per_minute=2, characters_per_minute=100)
    assert limits.allow_turn(90)
    assert not limits.allow_turn(20)
    assert limits.allow_turn(10)
    assert not limits.allow_turn(0)
    now[0] = 60
    assert limits.allow_turn(100)


def test_daily_time_runs_out_and_resets():
    now, limits = make(minutes_per_day=1)
    limits.use(60)
    with pytest.raises(Refused, match="tomorrow"):
        limits.use(1)
    with pytest.raises(Refused):
        limits.open_session()
    now[0] = 86400
    limits.open_session()
