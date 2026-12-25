"""Family words, checked in code because a wrong one changes who is being talked about.

A concept is a family role. "gm" and "gf" mean the side of the family wasn't said; "gm_p" and
"gm_m" are the father's and mother's side.
"""

import re
import unicodedata
from dataclasses import dataclass
from functools import lru_cache

GLOSSARY: dict[str, dict[str, list[str]]] = {
    # The first form is the one we ask for.
    "en-IN": {
        "ignore": ["mother-in-law", "father-in-law", "mother tongue"],
        "gm": ["grandma", "grandmother", "grandmom", "granny", "grand ma"],
        "gm_p": ["nanamma", "naanamma", "nannamma", "dadi maa", "dadi ma", "dadi"],
        "gm_m": ["ammamma", "nani maa", "nani ma", "nani"],
        "gf": [
            "grandpa", "grandfather", "granddad", "grandad", "grand pa",
            "thathayya", "tatayya", "thatha",
        ],
        "gf_p": ["dadaji", "dada ji"],
        "gf_m": ["nanaji", "nana ji"],
        "father": ["dad", "father", "daddy", "papa", "nanna", "naanna"],
        "mother": ["mom", "mother", "mommy", "mummy", "mum", "amma", "maa"],
        "uncle": ["uncle", "mavayya", "mamayya", "babai", "chacha"],
        "aunt": ["aunt", "aunty", "auntie", "attayya", "pinni", "mausi", "bua", "chachi"],
    },
    "te-IN": {
        "gm": ["గ్రాండ్మా", "గ్రాండ్మదర్", "గ్రాంమా"],
        "gm_p": ["నానమ్మ", "నాయనమ్మ"],
        "gm_m": ["అమ్మమ్మ"],
        "gf": ["తాతయ్య", "తాత", "గ్రాండ్పా"],
        "father": ["నాన్న", "డాడీ", "డాడ్"],
        "mother": ["అమ్మ", "మమ్మీ", "మామ్"],
        "uncle": ["అంకుల్", "మామయ్య", "మావయ్య", "బాబాయ్", "బాబాయి", "పెదనాన్న", "పెద్దనాన్న", "చిన్నాన్న"],
        "aunt": ["ఆంటీ", "అత్తయ్య", "అత్త", "పిన్ని", "పెద్దమ్మ", "చిన్నమ్మ"],
    },
    "hi-IN": {
        "gm": ["ग्रैंडमा", "ग्रैंडमदर"],
        "gm_p": ["दादी", "दादी माँ", "दादीमाँ", "नानम्मा", "नानाम्मा", "नानम्म", "नानाम्म"],
        "gm_m": ["नानी", "नानी माँ", "अम्मम्मा"],
        "gf": ["ग्रैंडपा", "तातय्या"],
        "gf_p": ["दादाजी", "दादा"],
        "gf_m": ["नानाजी", "नाना"],
        "father": ["पापा", "पिताजी", "पिता", "डैडी", "डैड", "बाबूजी"],
        "mother": ["माँ", "मम्मी", "मम्मा", "अम्मा", "माता", "मॉम"],
        "uncle": ["अंकल", "चाचा", "मामा", "ताऊ", "फूफा", "मौसा"],
        "aunt": ["आंटी", "चाची", "मामी", "मौसी", "मासी", "बुआ", "ताई"],
    },
}  # fmt: skip

# Telugu joins endings to the word. These words are short enough to begin other words
# (అమ్మాయి girl, మామిడి mango), so only these endings count.
TE_ENDINGS = r"(?:ా|లు|ల|గారు|గారూ|గారి|కి|కు|ని|ను|తో|లా|దే|ది|వి|కే|నే|వాళ్ళు|వాళ్లు|కూడా|కంటే|కోసం|మీద)"
TE_POSSESSOR = r"(?:మీ|నీ|మా|నా|వాళ్ళ|వాళ్ల|వాడి|దాని|తన)"


@dataclass(frozen=True)
class Word:
    concept: str
    text: str


@dataclass(frozen=True)
class Problem:
    kind: str  # "missing" or "added"
    concept: str
    word: str  # as said for "missing", as written for "added"


def clean(text: str) -> str:
    # Joiners vary between models, and माँ is often written मां.
    text = unicodedata.normalize("NFC", text).replace("\u200c", "").replace("\u200d", "")
    return text.replace("मां", "माँ")


@lru_cache
def _pattern(language: str) -> tuple[re.Pattern, dict[str, str]]:
    owner = {clean(f): c for c, forms in GLOSSARY[language].items() for f in forms}
    forms = "|".join(re.escape(f) for f in sorted(owner, key=len, reverse=True))
    if language == "en-IN":
        return re.compile(rf"(?<!\w)({forms})(?:'s|’s|s)?(?!\w)", re.I), owner
    letters = {"te-IN": "\u0c00-\u0c7f", "hi-IN": "\u0900-\u0963\u0966-\u097f"}[language]
    ending = rf"{TE_ENDINGS}{{0,2}}" if language == "te-IN" else r"(?:[ -]?जी|ओं|यों|एँ)?"
    return re.compile(rf"(?<![{letters}])({forms}){ending}(?![{letters}])"), owner


def find(text: str, language: str) -> list[Word]:
    pattern, owner = _pattern(language)
    words = []
    for match in pattern.finditer(clean(text)):
        concept = owner[match[1].lower() if language == "en-IN" else match[1]]
        if concept != "ignore":
            words.append(Word(concept, match[1]))
    return words


def drop_endearments(text: str) -> str:
    """Remove అమ్మా and నాన్నా used as "dear", which is how Telugu elders address children."""
    text = clean(text)
    text = re.sub(r"(?<![\u0c00-\u0c7f])(?:అమ్మా|నాన్నా)(?![\u0c00-\u0c7f])", " ", text)
    return re.sub(
        r"(?<![\u0c00-\u0c7f])(?<!మీ )(?<!నీ )(?<!మా )(?<!నా )(?<!తన )(?<!వాళ్ళ )(?<!వాళ్ల )"
        r"(?:అమ్మ|నాన్న)(?=\s*(?:[,.!?]|$))",
        " ",
        text,
    )


def _family(concept: str) -> str:
    return concept.split("_")[0]


def matches(wanted: str, got: str) -> bool:
    """A specific side of the family must match; an unsaid side matches either."""
    return wanted == got or (
        _family(wanted) == _family(got)
        and wanted.split("_")[1:] != got.split("_")[1:]
        and "_" not in min(wanted, got, key=len)
    )


def wanted_words(source: str, language: str, listener: str = "", elder: bool = False) -> list[Word]:
    """Family words the translation must carry.

    "Grandma" said to your father's mother means her, so it takes her side of the family.
    """
    if elder and language == "te-IN":
        source = drop_endearments(source)
    return [
        Word(listener, w.text)
        if w.concept in ("gm", "gf") and _family(listener) == w.concept
        else w
        for w in find(source, language)
    ]


def preferred(concept: str, language: str) -> str:
    forms = GLOSSARY[language]
    for option in (concept, f"{concept}_p", _family(concept)):
        if option in forms and not (language != "en-IN" and option in ("gm",)):
            return forms[option][0]
    return forms[f"{_family(concept)}_p"][0]


def check(wanted: list[Word], output: str, language: str) -> list[Problem]:
    got = find(output, language)
    missing = {
        w.concept: Problem("missing", w.concept, w.text)
        for w in wanted
        if not any(matches(w.concept, g.concept) for g in got)
    }
    added = {
        g.concept: Problem("added", g.concept, g.text)
        for g in got
        if not any(matches(w.concept, g.concept) for w in wanted)
    }
    return [*missing.values(), *added.values()]
