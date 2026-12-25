"""Decide which of two people spoke.

Saaras auto-detection labelled every Hindi line in our test as English, so the same audio goes to
two streams: one set to English, one to the elder's language. The English stream writes Telugu and
Hindi in Latin letters ("Nenu baagunnanu"), so few of its words are real English words.
"""

import re

from wordfreq import zipf_frequency

COMMON = 4.0  # about 10 uses per million words
ENGLISH_SHARE = 0.6
# Romanised Telugu and Hindi words that are also common English spellings.
LOOKALIKES = {"main", "par", "ho", "hai", "aa", "are", "to", "the", "me", "ham", "sab", "ne", "se"}


def english_share(text: str) -> float:
    words = re.findall(r"[a-z]+(?:'[a-z]+)?", text.lower())
    if not words:
        return 0.0
    return sum(zipf_frequency(w, "en") >= COMMON for w in words) / len(words)


def is_english(text_from_english_stream: str) -> bool:
    share = english_share(text_from_english_stream)
    if share < ENGLISH_SHARE:
        return False
    words = re.findall(r"[a-z]+", text_from_english_stream.lower())
    # A sentence made only of lookalikes is not evidence of English.
    return any(w not in LOOKALIKES and zipf_frequency(w, "en") >= COMMON for w in words)
