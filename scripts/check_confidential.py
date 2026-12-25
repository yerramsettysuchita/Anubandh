"""Fail if a private term or private file is about to be committed.

The terms are never written here. They are read from two ignored local files:
  .env                    SARVAM_TTS_MODEL_PRIMARY
  docs_private/*links*.md every http(s) link

Usage:
  python scripts/check_confidential.py            scan files git would commit
  python scripts/check_confidential.py FILE...    scan given files (e.g. a commit message)
  python scripts/check_confidential.py --require  also fail if no terms are configured

Exit codes: 0 clean, 1 found something, 2 not configured properly.
Matches are reported by file and line only, so the output is safe to share.
"""

import argparse
import os
import re
import subprocess
import sys
from pathlib import Path
from urllib.parse import urlsplit

ENV_NAME = "SARVAM_TTS_MODEL_PRIMARY"
LINKS_GLOB = "docs_private/*links*.md"
SKIP_DIRS = {".git", "node_modules", ".venv", ".next", "__pycache__", ".pytest_cache"}
# Hosts we cite publicly: for these the private part is the path, not the host.
PUBLIC_HOSTS = {"docs.sarvam.ai", "www.sarvam.ai", "sarvam.ai", "api.sarvam.ai", "github.com"}


def is_private(rel: str) -> bool:
    name = rel.rsplit("/", 1)[-1]
    return (
        rel.startswith("docs_private/")
        or (rel.startswith("docs/") and "feedback" in name.lower())
        or (name.startswith(".env") and name != ".env.example")
    )


def model_pattern(name: str) -> re.Pattern:
    """Match the name however it is punctuated: a:b-1, a b 1, A_B1."""
    parts = re.findall(r"[a-z]+|\d+", name.lower())
    return re.compile(r"(?<![a-z0-9])" + r"[\W_]*".join(parts) + r"(?![a-z0-9])", re.I)


def load_patterns(root: Path) -> tuple[list[re.Pattern], list[str]]:
    patterns, missing = [], []

    env = root / ".env"
    text = env.read_text("utf-8-sig") if env.exists() else ""
    found = re.search(rf"^[ \t]*(?:export[ \t]+)?{ENV_NAME}[ \t]*=[ \t]*([^\s#]+)", text, re.M)
    value = found.group(1).strip("\"'") if found else ""
    if re.search(r"[a-z0-9]", value, re.I):
        patterns.append(model_pattern(value))
    else:
        missing.append(f"{ENV_NAME} in .env")

    text = "\n".join(p.read_text("utf-8-sig") for p in sorted(root.glob(LINKS_GLOB)))
    terms = set()
    for url in re.findall(r"https?://[^\s<>()\[\]\"'`]+", text):
        parts = urlsplit(url)
        host = (parts.hostname or "").lower()
        path = parts.path.rstrip("/.,").removesuffix(".md")
        if host and host not in PUBLIC_HOSTS:
            terms.add(host)
        elif path:
            terms.add(host + path)
    if terms:
        patterns += [re.compile(re.escape(t), re.I) for t in sorted(terms)]
    else:
        missing.append(f"a link in {LINKS_GLOB}")
    return patterns, missing


def candidate_files(root: Path) -> list[str]:
    if (root / ".git").exists():
        # Tracked files plus new files that are not ignored.
        out = subprocess.run(
            ["git", "ls-files", "-z", "--cached", "--others", "--exclude-standard"],
            cwd=root, capture_output=True, check=True,
        ).stdout
        return sorted({f for f in out.decode("utf-8").split("\0") if f})
    files = []
    for folder, dirs, names in os.walk(root):
        dirs[:] = [d for d in dirs if d not in SKIP_DIRS]
        rels = ((Path(folder) / n).relative_to(root).as_posix() for n in names)
        files += [r for r in rels if not is_private(r)]
    return sorted(files)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Check for private terms before committing.")
    parser.add_argument("files", nargs="*")
    parser.add_argument("--root", type=Path, default=Path(__file__).resolve().parents[1])
    parser.add_argument("--require", action="store_true")
    args = parser.parse_args(argv)

    patterns, missing = load_patterns(args.root)
    problems = []

    files = args.files or candidate_files(args.root)
    for rel in files:
        if not args.files and is_private(rel):
            problems.append(f"{rel}: private file is not ignored by git")
            continue
        path = Path(rel) if args.files else args.root / rel
        if not args.files and any(p.search(rel) for p in patterns):
            problems.append("a file name contains a private term")
        if not path.is_file():
            if args.files:
                print(f"Cannot read {rel}", file=sys.stderr)
                return 2
            continue  # deleted in the working tree
        text = path.read_bytes().decode("utf-8", "ignore")
        for number, line in enumerate(text.splitlines(), 1):
            if any(p.search(line) for p in patterns):
                problems.append(f"{rel}:{number}: private term")

    for problem in problems:
        print(problem)
    if problems:
        return 1
    if missing:
        print("Not configured: " + "; ".join(missing), file=sys.stderr)
        # One of two set is a mistake. None set is normal in a fresh public clone.
        if args.require or len(missing) == 1:
            return 2
    print(f"Checked {len(files)} files against {len(patterns)} private terms: clean.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
