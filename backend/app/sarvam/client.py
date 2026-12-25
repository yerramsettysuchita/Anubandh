"""Sarvam calls with explicit models, retries, per-stage timing and speech fallback."""

import asyncio
import base64
import json
import logging
import random
import re
import time
from collections.abc import AsyncIterator, Awaitable, Callable
from dataclasses import dataclass, field

import httpx
from pydantic import BaseModel, ValidationError
from sarvamai import AsyncSarvamAI
from sarvamai.core.api_error import ApiError

from app.config import Settings

from .errors import SarvamError, describe_body, redactor

log = logging.getLogger(__name__)

BASE_URL = "https://api.sarvam.ai"
STT_MODEL = "saaras:v4"
CHAT_MODEL = "sarvam-105b"
LIVE_CHAT_MODEL = "sarvam-105b-conversations"
DECISION_MODEL = "sarvam-prism"
SILENCE_MS = 400
LIVE_SAMPLE_RATE = 24000
ONE_LINE = "Reply with compact JSON on a single line, with no blank space around it."
EXPRESSIVE_LABEL = "Sarvam's latest TTS model"
LIVE_LABEL = "Bulbul v4 Flash"
EXPRESSIVE_MAX_CHARS = 500  # tags included
EXPRESSIVE_TIMEOUT_S = 90
LIVE_TIMEOUT_S = 15
TAG = re.compile(r"</?[a-z]+>|\[/?[A-Z]+\]")


@dataclass(frozen=True)
class Timing:
    stage: str
    ms: int
    attempts: int


@dataclass(frozen=True)
class Clip:
    audio: bytes = field(repr=False)
    made_by: str  # public label only
    timing: Timing
    fallback_reason: str | None = None
    warnings: int = 0


def strip_tags(script: str) -> str:
    """Remove emotion and sound tags, so a model without them never reads them aloud."""
    return re.sub(r"[ \t]{2,}", " ", TAG.sub(" ", script)).strip()


class SarvamClient:
    def __init__(self, settings: Settings, http: httpx.AsyncClient | None = None) -> None:
        self._key = settings.sarvam_api_key.get_secret_value()
        self._expressive_model = settings.sarvam_tts_model_primary.get_secret_value()
        self._live_model = settings.sarvam_tts_model_fallback
        self._redact = redactor(self._expressive_model)
        self._http = http or httpx.AsyncClient(timeout=LIVE_TIMEOUT_S)
        self._sdk = AsyncSarvamAI(api_subscription_key=self._key, httpx_client=self._http)

    async def aclose(self) -> None:
        await self._http.aclose()

    async def _call[T](
        self, stage: str, fn: Callable[[], Awaitable[T]], attempts: int = 3
    ) -> tuple[T, Timing]:
        """Run one stage. The time includes retries, because that is what the user waits for."""
        start = time.perf_counter()
        for attempt in range(1, attempts + 1):
            try:
                result = await fn()
            except (ApiError, httpx.HTTPError, SarvamError) as exc:
                error = self._to_error(stage, exc)
                if attempt == attempts or not error.retryable:
                    log.warning("%s after %d attempt(s)", error, attempt)
                    raise error from None  # the original may carry private text
                delay = error.retry_after or 0.4 * 2 ** (attempt - 1) * random.uniform(0.75, 1.25)
                await asyncio.sleep(delay)
            else:
                ms = round((time.perf_counter() - start) * 1000)
                log.info("%s took %d ms in %d attempt(s)", stage, ms, attempt)
                return result, Timing(stage, ms, attempt)
        raise AssertionError("unreachable")

    def _to_error(self, stage: str, exc: Exception) -> SarvamError:
        if isinstance(exc, SarvamError):
            return exc
        if isinstance(exc, ApiError):
            return self._http_error(stage, exc.status_code, exc.body, exc.headers or {})
        return SarvamError(stage, type(exc).__name__)

    def _http_error(self, stage: str, status: int | None, body, headers) -> SarvamError:
        message, code = describe_body(body)
        wait = {k.lower(): v for k, v in dict(headers).items()}.get("retry-after", "")
        retry_after = min(float(wait), 30) if wait.replace(".", "", 1).isdigit() else None
        return SarvamError(stage, self._redact(message), status, code, retry_after)

    async def translate(
        self,
        text: str,
        source: str,
        target: str,
        model: str,
        mode: str,
        speaker_gender: str | None = None,
    ) -> tuple[str, Timing]:
        # https://docs.sarvam.ai/api-reference/text/translate-text.md
        # mayura:v1 has colloquial modes; sarvam-translate:v1 accepts only "formal".
        extra = {"speaker_gender": speaker_gender} if speaker_gender else {}
        response, timing = await self._call(
            "translate",
            lambda: self._sdk.text.translate(
                input=text,
                source_language_code=source,
                target_language_code=target,
                model=model,
                mode=mode,
                request_options={"timeout_in_seconds": LIVE_TIMEOUT_S, "max_retries": 0},
                **extra,
            ),
        )
        return response.translated_text, timing

    async def chat(self, messages: list[dict[str, str]]) -> tuple[str, Timing]:
        """A short, fast reply for live use. This model runs without reasoning."""
        # https://docs.sarvam.ai/api/token-factory/chat-completions.md
        response, timing = await self._call(
            "chat",
            lambda: self._sdk.chat.completions_v2(
                model=LIVE_CHAT_MODEL,
                messages=messages,
                temperature=0,
                max_tokens=400,
                request_options={"timeout_in_seconds": 6, "max_retries": 0},
            ),
            attempts=2,
        )
        return (response.choices[0].message.content or "").strip(), timing

    async def decide(self, state: dict, questions: dict) -> tuple[dict, Timing]:
        """Probabilities for set questions. It never writes text."""
        # https://docs.sarvam.ai/api/token-factory/decisions-api.md
        response, timing = await self._call(
            "decide",
            lambda: self._sdk.decisions.create(
                model=DECISION_MODEL,
                state=state,
                questions=questions,
                request_options={"timeout_in_seconds": 15, "max_retries": 0},
            ),
            attempts=2,
        )
        return response.answers, timing

    def listen(self, language: str, keyterms: list[str]):
        """Open a live speech-to-text stream. Use as an async context manager."""
        # Raw 16 kHz mono PCM. keyterms bias final transcripts towards family names.
        # https://docs.sarvam.ai/api-reference/speech-to-text/transcribe/realtime/ws.md
        return self._sdk.speech_to_text_realtime_streaming.connect(
            model=STT_MODEL,
            language_code=language,
            mode="transcribe",
            stream_type="fast",
            silence_duration_ms=str(SILENCE_MS),
            keyterms=json.dumps(keyterms, ensure_ascii=False),
        )

    def speech_socket(self):
        """Open a live speech socket that can stay warm between turns. Async context manager."""
        # Configure it first, then send text and flush. It closes after 60 s without a message.
        # https://docs.sarvam.ai/api/api-guides-tutorials/text-to-speech/streaming-api/web-socket.md
        return self._sdk.text_to_speech_streaming.connect(
            model=self._live_model, send_completion_event="true"
        )

    async def transcribe(
        self, wav: bytes, language: str, mode: str = "transcribe"
    ) -> tuple[str, Timing]:
        # Clips up to 30 s. mode="translate" returns English.
        # https://docs.sarvam.ai/api-reference/speech-to-text/transcribe.md
        response, timing = await self._call(
            "stt",
            lambda: self._sdk.speech_to_text.transcribe(
                file=("clip.wav", wav, "audio/wav"),
                model=STT_MODEL,
                mode=mode,
                language_code=language,
                request_options={"timeout_in_seconds": 30, "max_retries": 0},
            ),
        )
        return response.transcript, timing

    async def extract[M: BaseModel](
        self, instructions: str, text: str, schema: type[M]
    ) -> tuple[M, Timing]:
        # Structured output: https://docs.sarvam.ai/api/token-factory/chat-completions.md
        # Reasoning tokens count towards max_tokens, so leave room for them.
        warmth = iter((0, 0.3, 0.6))

        async def once() -> M:
            response = await self._sdk.chat.completions_v2(
                model=CHAT_MODEL,
                messages=[
                    {"role": "system", "content": f"{instructions}\n{ONE_LINE}"},
                    {"role": "user", "content": text},
                ],
                response_format={
                    "type": "json_schema",
                    "json_schema": {
                        "name": schema.__name__,
                        "strict": True,
                        "schema": schema.model_json_schema(),
                    },
                },
                temperature=next(warmth),
                max_tokens=4096,
                request_options={"timeout_in_seconds": 60, "max_retries": 0},
            )
            try:
                return schema.model_validate_json(response.choices[0].message.content or "")
            except ValidationError:
                # Now and then it writes blank lines until it runs out of room. Asked the
                # same way it does so again, so each new try is a little less strict.
                raise SarvamError("extract", "unfinished reply") from None

        return await self._call("extract", once)

    async def speak_live(self, text: str, language: str, speaker: str) -> AsyncIterator[bytes]:
        """Stream 24 kHz mono 16-bit PCM. Retries only before any audio has played."""

        # https://docs.sarvam.ai/api/api-guides-tutorials/text-to-speech/streaming-api/http-stream.md
        async def first_chunk():
            stream = self._sdk.text_to_speech.convert_stream(
                text=text,
                language_code=language,
                model=self._live_model,
                speaker=speaker,
                output_audio_codec="linear16",
                speech_sample_rate=LIVE_SAMPLE_RATE,
                request_options={"timeout_in_seconds": LIVE_TIMEOUT_S, "max_retries": 0},
            )
            try:
                return await anext(stream), stream
            except StopAsyncIteration:
                raise SarvamError("tts_first_audio", "empty audio") from None

        (chunk, stream), _ = await self._call("tts_first_audio", first_chunk)
        yield chunk
        try:
            async for chunk in stream:
                yield chunk
        except (ApiError, httpx.HTTPError) as exc:
            raise self._to_error("tts_stream", exc) from None

    async def speak_expressive(
        self,
        script: str,
        language: str,
        speaker: str,
        delivery: dict[str, float] | None = None,
    ) -> Clip:
        """Make a clip ahead of time. Falls back to the live model with the tags removed.

        delivery can set pitch (-0.5 to 0.5) and pace (0.5 to 2.0).
        """
        if len(script) > EXPRESSIVE_MAX_CHARS:
            raise ValueError(f"Script is over {EXPRESSIVE_MAX_CHARS} characters; split it up.")
        reason = "not_configured"
        if self._expressive_model:
            try:
                (audio, warnings), timing = await self._call(
                    "tts_expressive",
                    lambda: self._post_expressive(script, language, speaker, delivery),
                    attempts=2,
                )
                return Clip(audio, EXPRESSIVE_LABEL, timing, warnings=warnings)
            except SarvamError as error:
                if error.status in (401, 402, 403):
                    raise  # a key or credit problem would stop the fallback too
                reason = "not_enabled" if error.status == 422 else "unavailable"
        return await self.speak_flash(strip_tags(script), language, speaker, reason, delivery)

    async def _post_expressive(
        self, script: str, language: str, speaker: str, delivery: dict[str, float] | None = None
    ) -> tuple[bytes, int]:
        # Plain REST, so the project stays on the stable SDK.
        # https://docs.sarvam.ai/api-reference/text-to-speech/convert.md
        response = await self._http.post(
            f"{BASE_URL}/text-to-speech",
            headers={"api-subscription-key": self._key},
            json={
                "text": script,
                "language_code": language,
                "model": self._expressive_model,
                "speaker": speaker,
                **(delivery or {}),
            },
            timeout=EXPRESSIVE_TIMEOUT_S,
        )
        try:
            body = response.json()
        except ValueError:
            body = "unreadable response"
        if response.is_error:
            raise self._http_error("tts_expressive", response.status_code, body, response.headers)
        if not isinstance(body, dict) or not body.get("audios"):
            raise SarvamError("tts_expressive", "no audio in response", response.status_code)
        return base64.b64decode(body["audios"][0]), len(body.get("warnings") or [])

    async def speak_flash(
        self,
        text: str,
        language: str,
        speaker: str,
        reason: str | None = None,
        delivery: dict[str, float] | None = None,
    ) -> Clip:
        # https://docs.sarvam.ai/api-reference/text-to-speech/convert.md
        response, timing = await self._call(
            "tts_fallback",
            lambda: self._sdk.text_to_speech.convert(
                text=text,
                language_code=language,
                model=self._live_model,
                speaker=speaker,
                request_options={"timeout_in_seconds": 60, "max_retries": 0},
                **(delivery or {}),
            ),
        )
        return Clip(base64.b64decode(response.audios[0]), LIVE_LABEL, timing, reason)
