"""Kinship accuracy, before and after the guard. Run from backend/: python -m evals.run_kinship

"Before" is Sarvam 105B told who is speaking to whom. "After" adds the hint, check, retry and
fallback. The expected words are written by hand in kinship.json, apart from the guard's glossary.
Paced for the 60 requests a minute limit on 105B, so it takes about two and a half minutes.
"""

import asyncio
import json
import sys
from pathlib import Path

from app import kin
from app.config import ROOT, get_settings
from app.interpret import Family, interpret
from app.sarvam import SarvamClient

PHRASES = json.loads(Path(__file__).with_name("kinship.json").read_text("utf-8"))
FAMILIES = [
    Family(
        young_name="Arjun",
        young_gender="male",
        elder_name=name,
        elder_relation="gm_p",
        elder_language=language,
    )
    for name, language in (("Lakshmi", "te-IN"), ("Kamala", "hi-IN"))
]


def correct(expected: list[list[str]], text: str, language: str) -> bool:
    """Each expected word is there, and there are no more family roles than expected."""
    found = {w.text: w.concept for w in kin.find(text, language)}
    hits = [any(kin.clean(w) in f for f in found for w in group) for group in expected]
    return all(hits) and len(set(found.values())) == len(expected)


async def main() -> None:
    client = SarvamClient(get_settings())
    jobs = [(p, f, g) for g in (False, True) for f in FAMILIES for p in PHRASES]

    async def run(number, phrase, family, guard):
        await asyncio.sleep(number * 1.15)
        return await interpret(client, family, phrase["en"], to_elder=True, guard=guard)

    results = await asyncio.gather(*(run(n, *job) for n, job in enumerate(jobs)))
    await client.aclose()

    rows = []
    for (phrase, family, guard), result in zip(jobs, results, strict=True):
        language = family.elder_language
        rows.append(
            {
                "id": phrase["id"],
                "en": phrase["en"],
                "language": language,
                "guard": guard,
                "ok": correct(phrase["kin"][language], result.text, language),
                "has_kin": bool(phrase["kin"][language]),
                "text": result.text,
                "engine": result.engine,
                "retried": result.retried,
                "ms": result.ms,
            }
        )
    out = ROOT / "docs_private" / "results" / "kinship.json"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(rows, ensure_ascii=False, indent=1), "utf-8")
    for guard in (False, True):
        for language in ("te-IN", "hi-IN"):
            part = [r for r in rows if r["guard"] == guard and r["language"] == language]
            named = [r for r in part if r["has_kin"]]
            print(
                "after " if guard else "before",
                language,
                f"all {sum(r['ok'] for r in part)}/{len(part)}",
                f"with a family word {sum(r['ok'] for r in named)}/{len(named)}",
                f"retried {sum(r['retried'] for r in part)}",
                f"fell back {sum(r['engine'] != '105b' for r in part)}",
            )


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    asyncio.run(main())
