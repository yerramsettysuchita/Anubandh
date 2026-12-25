# Walkthrough notes

One entry per task: what, why, alternatives, how to explain it.

## Dec 25, 2026: project setup

**What.** Wrote the project rules and design notes, checked the Sarvam docs, and added `.gitignore`, `.env.example` and `scripts/check_confidential.py`.

**Why.** Model names, limits and defaults change, so we read the current docs before writing code. The check stops private settings from reaching a public repo.

**Alternatives.** Listing the private terms in the script would itself publish them, so it reads them from ignored local files.

**How to explain it.** "We read the docs before writing code, and made leaking a secret hard before there was one to leak."

## Dec 25, 2026: Sarvam client and app shell

**What.** A FastAPI backend with one Sarvam client, unit tests, a real smoke test (`python -m app.smoke`), and a Next.js shell.

**Why.** Every call goes through one place, so retries, timing and error messages behave the same everywhere. Errors a retry can't fix, such as empty credits, are never retried.

**Alternatives.** The SDK has its own retries, but they would hide how long each stage really took.

**How to explain it.** "Unit tests prove our logic without spending credits. The smoke test proves the real services answer."

## Dec 25, 2026: more languages and deploy preparation

**What.** The smoke test now covers Tamil, Kannada and Malayalam as well as Telugu and Hindi. The frontend is ready to deploy, with its Node version pinned.

**Why.** A language is only supported once speaking, listening and translating have each worked in it.

**Alternatives.** Trusting the docs' language list. It says what should work, not what does with our settings.

**How to explain it.** "We tested every language we list."

## Dec 25, 2026: illustrated look

**What.** A new palette and type set, a small library of original SVG characters and home pieces, and a landing page with an animated family scene.

**Why.** A warm home says who this is for faster than a paragraph does. Drawing in code keeps it sharp at any size and small: the whole page is about 8 KB of compressed HTML.

**Alternatives.** Stock or generated pictures would be faster to add, but they can't change pose, are heavier, and wouldn't be ours.

**What testing caught.** The pause button changed its label while the swing kept moving, and reduced motion made the server and browser disagree about the page. Ambient movement is now CSS, which fixed both.

**Measured.** Lighthouse mobile, three local runs: performance 97, accessibility 100, best practices 100, SEO 100. Every text colour passes WCAG AA.

**How to explain it.** "Every person and object is drawn in code, so they can react, stay sharp and load quickly."

## Dec 25, 2026: a container for the backend

**What.** A Dockerfile that runs the backend on any container host as an ordinary user, with settings read only from the environment.

**Why.** Live audio needs a server that stays connected, which the website's host is not built for. The build accepts only a short list of files, so a stray private file can't end up in an image.

**Alternatives.** Listing files to leave out is more common, but it fails the day someone adds a new private file.

**How to explain it.** "The image contains the code and nothing else. Keys are handed to it when it starts."

## Dec 25, 2026: access code and usage limits

**What.** Live features need an access code. The server also limits sessions at once, turns and characters a minute, and minutes a day, and accepts connections only from our own pages.

**Why.** Every minute of use costs money, and a public address can be found by anyone. With no code set, the server refuses everyone, so a forgotten setting is safe.

**Alternatives.** Full accounts, which come later. Limits alone would still let a stranger use up the day.

**How to explain it.** "The key never leaves our server, and the server decides who may spend it and how much."

## Dec 25, 2026: drawings that can be posed

**What.** The characters now accept an exact arm position, lean and mouth shape, one of them can sit, and the window has a night version.

**Why.** Named poses were enough for a page, but not for movement that has to follow a sound frame by frame.

**Alternatives.** A separate set of drawings for each use, which would drift apart.

**How to explain it.** "One set of drawings, used everywhere."

**What testing caught.** The style tool skips files that git ignores, so pages kept out of the repo lost their styling. Those folders are now named explicitly, which overrides that.

## Dec 25, 2026: saying who it is for

**What.** The landing page and README now say that this is for families whose grandparents and grandchildren no longer share a language.

**Why.** "Across generations" alone left people asking why a family would need help to talk.

**Alternatives.** Quoting a statistic about language loss. We use none without an official source.

**How to explain it.** "They love each other. They just don't share a language any more."

## Dec 25, 2026: pitch and pace for prepared speech

**What.** The speech client can now set pitch and pace for clips made ahead of time.

**Why.** A voice can fit a character better when it is a little deeper or slower.

**Alternatives.** Changing the audio afterwards. Asking the speech service keeps it to one step.

**How to explain it.** "Same voice, slightly deeper and slower."

## Dec 25, 2026: accounts and storage

**What.** Sign-up with an access code, sessions, and a small database: SQLite on a laptop, Postgres when hosted. Passwords and sign-in tokens are stored only as hashes. Deleting an account deletes everything under it.

**Why.** People need to come back to their own data, and nobody else should reach it.

**Alternatives.** A sign-in service saves work but sends personal details to one more company.

**How to explain it.** "If someone copied our database, they still couldn't sign in as you."

## Dec 25, 2026: comparing words in Indian scripts

**What.** Text comparison now keeps vowel signs.

**Why.** The usual "letters only" pattern drops them in Telugu and Hindi, so two different words could look the same.

**How to explain it.** "In Telugu a vowel sign is part of the word, so our code has to treat it that way."

## Dec 25, 2026: encrypting what people save

**What.** Personal notes are encrypted before they reach the database, with a key that lives only in the environment.

**Why.** A copy of the database alone should tell nobody anything.

**Alternatives.** Relying on the host's disk encryption. That protects a stolen disk, not a leaked database.

**How to explain it.** "The database holds locked boxes. The key is kept somewhere else."

## Dec 25, 2026: replies that never finish

**What.** When a structured reply from the language model is cut off, we ask again, up to three times.

**Why.** In testing the model sometimes wrote blank lines until it ran out of room.

## Dec 26, 2026: trying again in a different way

**What.** When a structured reply from the language model is cut off, each new try is a little less strict.

**Why.** Asked the same way three times, it could fail the same way three times.

**Alternatives.** More tries of the same kind, which cost more and changed nothing.

**How to explain it.** "If a question confuses someone, ask it differently."
