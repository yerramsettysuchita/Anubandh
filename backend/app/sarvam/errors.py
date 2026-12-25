"""One error type for every Sarvam call, safe to log.

Status codes: https://docs.sarvam.ai/api/getting-started/errors-troubleshooting.md
"""

import re
from typing import Any

# 402 (no credits) and 422 are left out on purpose: retrying cannot fix them.
RETRYABLE = {429, 500, 502, 503, 504}
STATUS_HINT = "Sarvam may be degraded, check status.sarvam.ai"


class SarvamError(Exception):
    def __init__(
        self,
        stage: str,
        message: str,
        status: int | None = None,
        code: str | None = None,
        retry_after: float | None = None,
    ) -> None:
        super().__init__(f"{stage} failed ({status or 'no response'}): {message}")
        self.stage = stage
        self.status = status
        self.code = code
        self.retry_after = retry_after

    @property
    def retryable(self) -> bool:
        # No status means a timeout or a dropped connection.
        if self.code == "seat_budget_exhausted_error":
            return False
        return self.status is None or self.status in RETRYABLE

    @property
    def user_message(self) -> str:
        return STATUS_HINT if self.retryable else "Something went wrong with speech or translation."


def redactor(private_name: str):
    """Return a function that removes a private name however it is punctuated."""
    parts = re.findall(r"[a-z]+|\d+", private_name.lower())
    if not parts:
        return lambda text: text
    pattern = re.compile(r"(?<![a-z0-9])" + r"[\W_]*".join(parts) + r"(?![a-z0-9])", re.I)
    return lambda text: pattern.sub("[private model]", text)


def describe_body(body: Any) -> tuple[str, str | None]:
    """Pull the message and code out of Sarvam's error body, whose shape varies by service."""
    if hasattr(body, "model_dump"):
        body = body.model_dump()
    if isinstance(body, dict):
        error = body.get("error", body.get("detail", body))
        if hasattr(error, "model_dump"):
            error = error.model_dump()
        if isinstance(error, dict):
            return str(error.get("message") or "no message")[:300], error.get("code")
        return str(error)[:300], None
    return str(body)[:300], None
