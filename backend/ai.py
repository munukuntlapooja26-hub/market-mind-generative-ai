"""
ai.py - Generative AI Market Insights Module
Uses Google Gemini API to produce concise investment analysis.
"""

import os
import google.generativeai as genai
from dotenv import load_dotenv

load_dotenv()

GEMINI_API_KEY = os.getenv("GOOGLE_GEMINI_API_KEY")
print("Loaded gemini key:", GEMINI_API_KEY)
# Configure the Gemini client once at module load
if GEMINI_API_KEY:
    genai.configure(api_key=GEMINI_API_KEY)
else:
    print("Warning: GEMINI_API_KEY not set. AI insights will be unavailable.")


def generate_market_insight(
    company: str,
    ticker: str,
    price: float,
    change_pct: float | None,
    sentiment_score: float,
    sentiment_label: str,
    positive_pct: int,
    negative_pct: int,
    sample_headlines: list[str],
) -> str:
    """
    Generate a concise market analysis using Google Gemini.

    Args:
        company:         Company name.
        ticker:          Stock ticker symbol.
        price:           Current stock price.
        change_pct:      Daily price change percentage (can be None).
        sentiment_score: Composite sentiment score in [-1, 1].
        sentiment_label: 'POSITIVE', 'NEGATIVE', or 'NEUTRAL'.
        positive_pct:    % of positive headlines.
        negative_pct:    % of negative headlines.
        sample_headlines: Up to 5 recent news headlines.

    Returns:
        A markdown-formatted insight string (3-5 paragraphs).
    """
    if not GEMINI_API_KEY:
        return _fallback_insight(company, sentiment_label, price)

    # Format optional data
    change_str = f"{change_pct:+.2f}%" if change_pct is not None else "N/A"
    headlines_str = "\n".join(f"- {h}" for h in sample_headlines[:5]) or "No headlines available."

    prompt = f"""
You are a senior equity analyst at a top-tier investment bank.
Analyze the following market data and produce a sharp, concise investment brief.

## Input Data
- **Company**: {company} ({ticker})
- **Current Price**: ${price:.2f} (Daily Change: {change_str})
- **News Sentiment Score**: {sentiment_score:.2f} out of 1.0 ({sentiment_label})
- **Sentiment Breakdown**: {positive_pct}% positive news, {negative_pct}% negative news

## Recent Headlines
{headlines_str}

## Instructions
Write a 3-paragraph investment brief:
1. **Market Pulse** – Summarize the current market mood for this stock based on the price action and sentiment data.
2. **Key Drivers** – Identify the top 2-3 factors (from headlines or general knowledge) driving this company's market narrative right now.
3. **Analyst Take** – Offer a balanced, forward-looking perspective: short-term risk/reward. Keep language precise and professional.

Format output using clean markdown. Do NOT include any disclaimer about being an AI.
Keep the total response under 250 words.
""".strip()

    try:
        model = genai.GenerativeModel("gemini-1.5-flash")
        response = model.generate_content(prompt)
        return response.text.strip()

    except Exception as e:
        print(f"Gemini API error: {e}")
        return _fallback_insight(company, sentiment_label, price)


def _fallback_insight(company: str, sentiment_label: str, price: float) -> str:
    """
    Returns a basic insight when the Gemini API is unavailable.
    """
    tone = {
        "POSITIVE": "favorable sentiment may support near-term price appreciation",
        "NEGATIVE": "negative sentiment could weigh on the stock in the near term",
        "NEUTRAL":  "mixed signals warrant a cautious, wait-and-see approach",
    }.get(sentiment_label, "further research is recommended")

    return (
        f"**Market Pulse**\n"
        f"Based on available data, {company} is currently trading at ${price:.2f}. "
        f"Recent news sentiment is **{sentiment_label.lower()}**, suggesting that {tone}.\n\n"
        f"**Note**: Full AI analysis unavailable — check your GEMINI_API_KEY in the .env file."
    )
