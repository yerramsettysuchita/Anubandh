# Anubandh

Helping families talk across generations, for homes where grandparents and grandchildren no longer share a language. Built with Sarvam AI.

**Live:** https://anubandh-self.vercel.app/

Work in progress. More soon.

## Languages

Telugu, Hindi, Tamil, Kannada and Malayalam, each with English. All five pass the smoke test for speaking, listening and translating.

## Sarvam products used so far

| Product | Used for |
| --- | --- |
| Saaras v4 | speech to text, and speech to English text |
| Bulbul v4 Flash | text to speech |
| Mayura | colloquial translation |
| Sarvam Translate | formal translation |
| Sarvam 105B, through Token Factory | structured output |

Our Sarvam 105B calls go through Token Factory (`client.chat.completions_v2`). From the [Sarvam docs](https://docs.sarvam.ai/api/token-factory.md):

> Token Factory is how you call Sarvam 105B, Sarvam Prism and the open-weight models that run on Sarvam infrastructure.

## Day 1 results

Measured on December 25, 2026.

**Saaras v4 transcription.** Character match with the sentence we expected:

| Language | Match |
| --- | --- |
| Telugu | 99% |
| Hindi | 100% |
| Tamil | 100% |
| Kannada | 100% |
| Malayalam | 100% |

One short sentence per language, spoken by Bulbul. This shows that each language works. It is not an accuracy score for real voices.

**Bulbul v4 Flash, time to first audio:**

| Connection | Median | Slowest | Requests |
| --- | --- | --- | --- |
| WebSocket, already open | 0.14 s | 0.50 s | 20 |
| HTTP stream | 0.28 s | 0.29 s | 6 |

Measured from one computer, from sending the text to receiving the first audio data.

## Run it

You need [uv](https://docs.astral.sh/uv/), Node.js 24 and a [Sarvam API key](https://indus.sarvam.ai/key-management).

Copy `.env.example` to `.env` and set `SARVAM_API_KEY`. `SARVAM_TTS_MODEL_PRIMARY` is optional and can stay empty.

**Backend**

```bash
cd backend
uv sync
uv run uvicorn app.main:app --reload
```

Check it at http://localhost:8000/health.

**Frontend**

```bash
cd frontend
npm install
npm run dev
```

Open http://localhost:3000.

**Tests**

```bash
cd backend
uv run pytest
```

**Smoke test**

```bash
cd backend
uv run python -m app.smoke
```

This calls the real Sarvam APIs, so it uses a few credits. It saves its clips and a report in `docs_private/`, which git ignores.

---

Powered by [Sarvam AI](https://www.sarvam.ai)
