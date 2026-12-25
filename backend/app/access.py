"""Keep strangers from spending our Sarvam credits: an access code and usage limits.

Counts are kept in memory, so they restart with the server. That is enough for one small instance.
"""

import hmac
import time
from collections import deque
from collections.abc import Callable
from urllib.parse import urlsplit

MIN_CODE_LENGTH = 12  # long enough that guessing is hopeless


class Refused(Exception):
    """The reason is safe to show to the user."""

    def __init__(self, reason: str, message: str) -> None:
        super().__init__(message)
        self.reason = reason


def code_is_right(given: str, expected: str) -> bool:
    """No code set on the server means nobody gets in, never everybody."""
    if len(expected) < MIN_CODE_LENGTH:
        return False
    return hmac.compare_digest(given.strip().encode(), expected.encode())


def origin_is_allowed(origin: str | None, allowed: str, host: str | None = None) -> bool:
    """Browsers always send Origin on a WebSocket, so this stops other websites using ours."""
    if not origin:
        return False
    parts = urlsplit(origin)
    if host and parts.netloc == host:
        return True  # our own page, served by this same server
    return f"{parts.scheme}://{parts.netloc}" in {a.strip().rstrip("/") for a in allowed.split(",")}


class Limits:
    def __init__(
        self,
        sessions: int = 2,
        starts_per_minute: int = 6,
        turns_per_minute: int = 20,
        characters_per_minute: int = 2000,
        minutes_per_day: int = 60,
        clock: Callable[[], float] = time.monotonic,
    ) -> None:
        self.max_sessions = sessions
        self.starts_per_minute = starts_per_minute
        self.turns_per_minute = turns_per_minute
        self.characters_per_minute = characters_per_minute
        self.seconds_per_day = minutes_per_day * 60
        self._clock = clock
        self._active = 0
        self._starts: deque[float] = deque()
        self._turns: deque[tuple[float, int]] = deque()
        self._day_began = clock()
        self._used = 0.0

    def open_session(self) -> None:
        now = self._clock()
        while self._starts and now - self._starts[0] >= 60:
            self._starts.popleft()
        if self._active >= self.max_sessions or len(self._starts) >= self.starts_per_minute:
            raise Refused("busy", "Anubandh is busy. Please try again in a minute.")
        self.use(1)  # refuses when the day is already used up
        self._starts.append(now)
        self._active += 1

    def close_session(self) -> None:
        self._active -= 1

    def use(self, seconds: float) -> None:
        """Count listening time, which is what costs money even when nobody speaks."""
        now = self._clock()
        if now - self._day_began >= 86400:
            self._day_began, self._used = now, 0.0
        if self._used + seconds > self.seconds_per_day:
            raise Refused("daily_limit", "Today's talking time is used up. It resets tomorrow.")
        self._used += seconds

    def allow_turn(self, characters: int) -> bool:
        now = self._clock()
        while self._turns and now - self._turns[0][0] >= 60:
            self._turns.popleft()
        if (
            len(self._turns) >= self.turns_per_minute
            or sum(c for _, c in self._turns) + characters > self.characters_per_minute
        ):
            return False
        self._turns.append((now, characters))
        return True
