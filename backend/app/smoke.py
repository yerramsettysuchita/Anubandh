"""Call every Sarvam product we use once, for real, and record what passed.

Run from backend/:  python -m app.smoke
Uses credits. Clips and SARVAM_USAGE.md go to the ignored docs_private folder.
"""

import asyncio
import sys
from collections.abc import Awaitable, Callable
from datetime import datetime
from difflib import SequenceMatcher
from functools import partial
from pathlib import Path

from pydantic import BaseModel, ConfigDict

from app.config import ROOT, Settings, get_settings
from app.sarvam import SarvamClient

LOG_HEADING = "## Credit log"
PRIVATE = ROOT / "docs_private"
CLIPS = PRIVATE / "clips"
VOICES = {
    "te-IN": "kavitha_te_narration",
    "hi-IN": "roopa_hi_companion",
    "ta-IN": "meenakshi_ta_narration",
    "kn-IN": "hamsa_kn_narration",
    "ml-IN": "nimisha_ml_companion",
    "en-IN": "aparna_en_companion",
}
SPOKEN = {
    "te-IN": "అమ్మమ్మా, సంక్రాంతికి మేము ఇంటికి వస్తున్నాం.",
    "hi-IN": "नानी, इस दिवाली हम सब घर आ रहे हैं।",
    "ta-IN": "பாட்டி, பொங்கலுக்கு நாங்கள் வீட்டிற்கு வருகிறோம்.",
    "kn-IN": "ಅಜ್ಜಿ, ಹಬ್ಬಕ್ಕೆ ನಾವು ಮನೆಗೆ ಬರುತ್ತಿದ್ದೇವೆ.",
    "ml-IN": "അമ്മൂമ്മേ, ഓണത്തിന് ഞങ്ങൾ വീട്ടിലേക്ക് വരുന്നു.",
}
SCRIPT = {  # first and last letter of each script's Unicode block
    "te-IN": ("\u0c00", "\u0c7f"),
    "hi-IN": ("\u0900", "\u097f"),
    "ta-IN": ("\u0b80", "\u0bff"),
    "kn-IN": ("\u0c80", "\u0cff"),
    "ml-IN": ("\u0d00", "\u0d7f"),
}
ADDED = ("ta-IN", "kn-IN", "ml-IN")
TOKEN_FACTORY = """## Does our Sarvam 105B call count as Token Factory?

By Sarvam's docs, yes. The smoke test calls `client.chat.completions_v2(model="sarvam-105b")`,
which sends `POST /v2/chat/completions`.

> "Token Factory is how you call Sarvam 105B, Sarvam Prism and the open-weight models that run on
> Sarvam infrastructure."

Source: https://docs.sarvam.ai/api/token-factory.md

> "You call Sarvam 105B, Sarvam Prism, and the open-weight models through Token Factory."

Source: https://docs.sarvam.ai/api/getting-started/models.md

The docs don't say how the hackathon leaderboard counts products."""
EXPRESSIVE = {
    "te-IN": "<happy>అమ్మమ్మా! [LAUGH] నిన్ను చూసి ఎన్ని రోజులైందో! సంక్రాంతికి తప్పకుండా వస్తాను.",
    "hi-IN": "<happy>नानी! [LAUGH] आपकी बहुत याद आ रही थी। इस दिवाली हम ज़रूर मिलेंगे!",
}
CHAT = (
    "Nanamma: my knee hurts, I see the doctor on Monday. Ravi: I will call you on Monday evening."
)


class FollowUp(BaseModel):
    model_config = ConfigDict(extra="forbid")
    person: str
    what: str
    when: str


class Memory(BaseModel):
    model_config = ConfigDict(extra="forbid")
    follow_ups: list[FollowUp]


Row = tuple[str, str, bool, str]


async def check(product: str, test: str, run: Callable[[], Awaitable[tuple[bool, str]]]) -> Row:
    try:
        passed, detail = await run()
    except Exception as exc:  # report every failure instead of stopping at the first
        passed, detail = False, f"{type(exc).__name__}: {exc}"
    return product, test, passed, detail.replace("|", "/").replace("\n", " ")


def expressive_languages(settings: Settings) -> list[str]:
    """The expressive model is optional, so its checks run only when it is configured."""
    return list(EXPRESSIVE) if settings.sarvam_tts_model_primary.get_secret_value() else []


def save_report(path: Path, report: str) -> None:
    """Replace the last report but keep the hand-written credit log below it."""
    old = path.read_text("utf-8") if path.exists() else ""
    _, heading, log = old.partition(LOG_HEADING)
    path.write_text(report.rstrip() + "\n" + (f"\n{heading}{log}" if heading else ""), "utf-8")


async def main() -> int:
    CLIPS.mkdir(parents=True, exist_ok=True)
    settings = get_settings()
    client = SarvamClient(settings)

    async def translate(target: str, model: str, mode: str):
        text, timing = await client.translate(
            "Grandma, we are coming home for the festival.", "en-IN", target, model, mode
        )
        first, last = SCRIPT[target]
        return any(first <= c <= last for c in text), f"{timing.ms} ms: {text}"

    async def flash_then_saaras(language: str) -> list[Row]:
        clip = None

        async def speak():
            nonlocal clip
            clip = await client._speak_flash(SPOKEN[language], language, VOICES[language], None)
            (CLIPS / f"smoke_flash_{language}.wav").write_bytes(clip.audio)
            return len(clip.audio) > 10_000, f"{clip.timing.ms} ms, {len(clip.audio)} bytes"

        async def hear():
            text, timing = await client.transcribe(clip.audio, language)
            match = SequenceMatcher(None, SPOKEN[language], text).ratio()
            return match > 0.8, f"{timing.ms} ms, {match:.0%} match: {text}"

        async def hear_as_english():
            text, timing = await client.transcribe(clip.audio, language, "translate")
            return text.isascii() and "home" in text.lower(), f"{timing.ms} ms: {text}"

        first = await check("Bulbul v4 Flash", f"speak {language}", speak)
        return [
            first,
            *await asyncio.gather(
                check("Saaras v4", f"transcribe {language}", hear),
                check("Saaras v4", f"{language} speech to English", hear_as_english),
            ),
        ]

    async def live_stream():
        audio = b"".join(
            [c async for c in client.speak_live("Hello Grandma!", "en-IN", VOICES["en-IN"])]
        )
        (CLIPS / "smoke_flash_stream_en-IN.pcm").write_bytes(audio)
        return len(audio) > 2_000, f"{len(audio)} bytes"

    async def extract():
        memory, timing = await client.extract(
            "List the follow-ups in this family call.", CHAT, Memory
        )
        found = any("monday" in f.when.lower() for f in memory.follow_ups)
        return found, f"{timing.ms} ms: {memory.model_dump_json()}"

    async def expressive(language: str):
        clip = await client.speak_expressive(EXPRESSIVE[language], language, VOICES[language])
        (CLIPS / f"smoke_expressive_{language}.wav").write_bytes(clip.audio)
        detail = f"{clip.timing.ms} ms, made by {clip.made_by}, {clip.warnings} warnings"
        if clip.fallback_reason:
            detail += f", fell back: {clip.fallback_reason}"
        return clip.fallback_reason is None and len(clip.audio) > 10_000, detail

    latest = "Sarvam's latest TTS model"
    groups = await asyncio.gather(
        *(flash_then_saaras(language) for language in SPOKEN),
        asyncio.gather(
            check("Bulbul v4 Flash", "stream en-IN", live_stream),
            check(
                "Mayura",
                "en to te, colloquial",
                lambda: translate("te-IN", "mayura:v1", "modern-colloquial"),
            ),
            check(
                "Sarvam Translate",
                "en to hi, formal",
                lambda: translate("hi-IN", "sarvam-translate:v1", "formal"),
            ),
            *(
                check(
                    "Sarvam Translate",
                    f"en to {language[:2]}, formal",
                    partial(translate, language, "sarvam-translate:v1", "formal"),
                )
                for language in ADDED
            ),
            check("Sarvam 105B", "structured memory", extract),
            *(
                check(latest, f"expressive {language}", partial(expressive, language))
                for language in expressive_languages(settings)
            ),
        ),
    )
    await client.aclose()

    rows = sorted(row for group in groups for row in group)
    lines = [
        "# Sarvam usage (private)",
        "",
        f"Real API calls made by `python -m app.smoke` on {datetime.now():%Y-%m-%d %H:%M}.",
        "",
        "The speech-to-text clips were made with Bulbul, not recorded by people. A pass proves "
        "that the product is called and works, not how well it understands real voices.",
        "",
        "| Product | Test | Result | Detail |",
        "| --- | --- | --- | --- |",
        *(f"| {p} | {t} | {'PASS' if ok else 'FAIL'} | {d} |" for p, t, ok, d in rows),
        "",
        TOKEN_FACTORY,
        "",
        "Not called yet, so don't tick them: Sarvam Prism, Voice Cloning.",
        "",
    ]
    save_report(PRIVATE / "SARVAM_USAGE.md", "\n".join(lines))
    for product, test, ok, detail in rows:
        print("PASS" if ok else "FAIL", "|", product, "|", test, "|", detail)
    return 0 if all(row[2] for row in rows) else 1


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    sys.exit(asyncio.run(main()))
