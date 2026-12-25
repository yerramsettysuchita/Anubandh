import base64
import json
import logging

import httpx
import pytest
from pydantic import BaseModel

from app.config import Settings
from app.sarvam import SarvamClient, SarvamError
from app.sarvam.client import EXPRESSIVE_LABEL, LIVE_LABEL, strip_tags

PRIVATE = "secretmodel:v0-test"  # made up; the real value lives only in .env
AUDIO = b"RIFFfake"
OK = {"request_id": "r", "audios": [base64.b64encode(AUDIO).decode()]}


def make_client(handler, primary=PRIVATE):
    settings = Settings(
        _env_file=None,
        sarvam_api_key="k",
        sarvam_tts_model_primary=primary,
        sarvam_tts_model_fallback="bulbul:v4-flash",
    )
    return SarvamClient(settings, httpx.AsyncClient(transport=httpx.MockTransport(handler)))


@pytest.fixture(autouse=True)
def no_waiting(monkeypatch):
    waits = []

    async def sleep(seconds):
        waits.append(seconds)

    monkeypatch.setattr("app.sarvam.client.asyncio.sleep", sleep)
    return waits


def by_model(sent, primary_response):
    def handler(request):
        body = json.loads(request.content)
        sent.append(body)
        return primary_response if body["model"] == PRIVATE else httpx.Response(200, json=OK)

    return handler


async def test_expressive_uses_primary_with_tags():
    sent = []
    client = make_client(by_model(sent, httpx.Response(200, json=OK)))
    clip = await client.speak_expressive("<happy>Hi! [LAUGH] Bye", "hi-IN", "v")
    assert (clip.audio, clip.made_by, clip.fallback_reason) == (AUDIO, EXPRESSIVE_LABEL, None)
    assert [b["text"] for b in sent] == ["<happy>Hi! [LAUGH] Bye"]


@pytest.mark.parametrize(
    ("status", "reason", "tries"),
    [(422, "not_enabled", 1), (400, "unavailable", 1), (503, "unavailable", 2)],
)
async def test_expressive_falls_back_without_leaking(status, reason, tries, caplog):
    sent = []
    failure = httpx.Response(status, json={"error": {"message": f"{PRIVATE} no", "code": "c"}})
    client = make_client(by_model(sent, failure))
    with caplog.at_level(logging.DEBUG):
        clip = await client.speak_expressive("<happy>Hi! [LAUGH] Bye", "hi-IN", "v")
    assert (clip.made_by, clip.fallback_reason) == (LIVE_LABEL, reason)
    assert [b["model"] for b in sent] == [PRIVATE] * tries + ["bulbul:v4-flash"]
    assert sent[-1]["text"] == "Hi! Bye"
    assert "secretmodel" not in (caplog.text + repr(clip)).lower()


async def test_no_primary_configured_uses_flash():
    sent = []
    clip = await make_client(by_model(sent, None), primary="").speak_expressive("Hi", "hi-IN", "v")
    assert clip.fallback_reason == "not_configured" and len(sent) == 1


async def test_script_limit():
    with pytest.raises(ValueError, match="500"):
        await make_client(None).speak_expressive("a" * 501, "hi-IN", "v")


async def test_no_credits_is_never_retried():
    calls = []

    def handler(request):
        calls.append(1)
        return httpx.Response(402, json={"error": {"message": "No credits", "code": "q"}})

    client = make_client(handler)
    with pytest.raises(SarvamError) as error:
        await client.speak_expressive("Hi", "hi-IN", "v")
    assert error.value.status == 402 and len(calls) == 1


async def test_busy_then_ok_waits_as_told(no_waiting):
    replies = [
        httpx.Response(429, headers={"Retry-After": "2"}, json={"error": {"message": "busy"}}),
        httpx.Response(
            200,
            json={"request_id": "r", "translated_text": "ok", "source_language_code": "en-IN"},
        ),
    ]
    client = make_client(lambda request: replies.pop(0))
    text, timing = await client.translate("a", "en-IN", "te-IN", "mayura:v1", "formal")
    assert (text, timing.attempts, no_waiting) == ("ok", 2, [2.0])


async def test_timeout_is_retried_then_reported():
    calls = []

    def handler(request):
        calls.append(1)
        raise httpx.ReadTimeout("slow", request=request)

    with pytest.raises(SarvamError) as error:
        await make_client(handler).transcribe(b"x", "te-IN")
    assert len(calls) == 3 and "status.sarvam.ai" in error.value.user_message


async def test_live_stream_yields_audio():
    client = make_client(lambda request: httpx.Response(200, content=b"abc"))
    assert b"".join([c async for c in client.speak_live("Hi", "en-IN", "v")]) == b"abc"


def test_strip_tags_keeps_ordinary_text():
    assert strip_tags("<sad>Oh </sad>[SIGH] 2 < 3 [see note]") == "Oh 2 < 3 [see note]"


def test_private_settings_do_not_print():
    settings = Settings(_env_file=None, sarvam_api_key="k1", sarvam_tts_model_primary=PRIVATE)
    assert "k1" not in repr(settings) and PRIVATE not in repr(settings)


async def test_pitch_and_pace_reach_both_models():
    sent = []
    client = make_client(by_model(sent, httpx.Response(422, json={})))
    await client.speak_expressive("Hi", "te-IN", "v", {"pitch": -0.2, "pace": 0.85})
    assert [(b["model"], b["pitch"], b["pace"]) for b in sent] == [
        (PRIVATE, -0.2, 0.85),
        ("bulbul:v4-flash", -0.2, 0.85),
    ]


async def test_an_unfinished_reply_is_asked_for_again():
    class Reply(BaseModel):
        word: str

    contents, sent = ['{"word": "hi"\n \n \n', '{"word": "hi"}'], []

    def handler(request):
        sent.append(json.loads(request.content))
        message = {"role": "assistant", "content": contents[len(sent) - 1]}
        choice = {"index": 0, "message": message, "finish_reason": "stop"}
        return httpx.Response(
            200,
            json={"id": "c", "object": "chat.completion", "created": 1, "model": "m",
                  "choices": [choice]},
        )  # fmt: skip

    reply, timing = await make_client(handler).extract("Rules.", "Text.", Reply)
    assert (reply.word, timing.attempts, len(sent)) == ("hi", 2, 2)
