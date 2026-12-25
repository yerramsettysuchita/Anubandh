# Walkthrough notes

One entry per task: what, why, alternatives, how to explain it.

## Dec 25, 2026: project setup

**What.** Wrote the project rules and design notes, checked the Sarvam docs, and added `.gitignore`, `.env.example` and `scripts/check_confidential.py`.

**Why.** Model names, limits and defaults change, so we read the current docs before writing code. The check stops private settings from reaching a public repo.

**Alternatives.** Listing the private terms in the script would itself publish them, so it reads them from ignored local files.

**How to explain it.** "We read the docs before writing code, and made leaking a secret hard before there was one to leak."
