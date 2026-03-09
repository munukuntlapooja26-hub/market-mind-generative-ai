# MarketMind — Generative AI Market Sentiment Analyzer

> A hackathon project that fuses real-time stock data, AI-powered news sentiment, and Google Gemini to generate investment insights — all in a sleek terminal-style dashboard.

---

## Features

| # | Feature | Tech |
|---|---------|------|
| 1 | **Real-time stock prices** | `yfinance` — live price, daily % change, market cap |
| 2 | **Financial news collection** | NewsAPI — up to 10 recent headlines per query |
| 3 | **Sentiment analysis** | HuggingFace `distilbert-base-uncased-finetuned-sst-2-english` |
| 4 | **Generative AI insight** | Google Gemini 1.5 Flash — 3-paragraph analyst brief |
| 5 | **Web dashboard** | Plain HTML + JS — terminal aesthetic, no frameworks needed |

---

## Project Structure

```
marketmind-ai/
│
├── backend/
│   ├── app.py          ← Flask API server (entry point)
│   ├── data.py         ← Stock price + news fetching
│   ├── sentiment.py    ← HuggingFace sentiment pipeline
│   └── ai.py           ← Google Gemini insight generation
│
├── frontend/
│   └── index.html      ← Single-file web dashboard
│
├── .env.example        ← Environment variable template
├── requirements.txt    ← Python dependencies
└── README.md
```

---

## Setup

### 1 — Prerequisites

- Python 3.10 or higher
- pip

### 2 — Clone / download the project

```bash
cd marketmind-ai
```

### 3 — Install dependencies

```bash
pip install -r requirements.txt
```

> **Note:** The first run will download the HuggingFace `distilbert` model (~260 MB). This is cached locally for subsequent runs.

### 4 — Configure API keys

```bash
cp .env.example .env
```

Open `.env` and fill in your keys:

```env
NEWS_API_KEY=your_newsapi_key_here
GEMINI_API_KEY=your_gemini_api_key_here
```

**How to get the keys:**

- **NewsAPI**: Free at [newsapi.org/register](https://newsapi.org/register) — 100 requests/day on the free tier.
- **Gemini API**: Free at [aistudio.google.com/app/apikey](https://aistudio.google.com/app/apikey) — generous free tier.

---

## Running the App

### Start the backend

```bash
cd backend
python app.py
```

The API will start at `http://localhost:5000`.

You should see:
```
Loading sentiment model...
Sentiment model ready.
Starting MarketMind API on http://localhost:5000
```

### Open the frontend

Open `frontend/index.html` directly in your browser — no server needed:

```bash
# macOS
open frontend/index.html

# Linux
xdg-open frontend/index.html

# Windows
start frontend/index.html
```

---

## Using the Dashboard

1. Type a company name or ticker in the search bar (e.g. `Tesla`, `NVDA`, `Apple`)
2. Click **Analyze →** or press Enter
3. View:
   - Live stock price and daily change
   - Sentiment score with visual gauge
   - Per-headline sentiment breakdown
   - AI-generated market insight (Gemini)

**Quick-pick chips** are also available for popular tickers.

---

## API Reference

### `GET /analyze?company=<name>`

Returns a full market analysis for the given company.

**Example:**
```
GET http://localhost:5000/analyze?company=Tesla
```

**Response:**
```json
{
  "company":    "Tesla, Inc.",
  "ticker":     "TSLA",
  "price":      248.50,
  "currency":   "USD",
  "change_pct": -1.23,
  "market_cap": "$792.34B",
  "sentiment": {
    "score":        0.312,
    "label":        "POSITIVE",
    "positive_pct": 70,
    "negative_pct": 30,
    "total":        10,
    "breakdown":    [...]
  },
  "insight": "**Market Pulse**\n...",
  "headlines": ["Tesla reports record deliveries...", "..."]
}
```

---

## Tech Stack

| Layer | Technology |
|-------|-----------|
| Backend | Python 3.10, Flask 3.0 |
| NLP | HuggingFace Transformers (DistilBERT) |
| Generative AI | Google Gemini 1.5 Flash |
| Stock Data | yfinance (Yahoo Finance) |
| News | NewsAPI |
| Frontend | HTML5, CSS3 (custom properties), Vanilla JS |
| Fonts | Space Mono · Syne (Google Fonts) |

---

## Notes

- The sentiment model runs **locally** — no external NLP API calls needed.
- If `NEWS_API_KEY` is missing, sentiment analysis runs with an empty headline list (score = 0).
- If `GEMINI_API_KEY` is missing, a basic fallback insight is shown instead.
- Stock data requires an internet connection at runtime.

---

*Built for hackathon demo purposes. Not financial advice.*
