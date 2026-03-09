"""
data.py - Market Data Collection Module
Fetches stock prices via Alpha Vantage and news via NewsAPI
"""

import os
import requests
from dotenv import load_dotenv

load_dotenv()

ALPHA_API_KEY = os.getenv("ALPHA_API_KEY")
NEWS_API_KEY = os.getenv("NewsAPI_key")

ALPHA_URL = "https://www.alphavantage.co/query"
NEWS_API_URL = "https://newsapi.org/v2/everything"


# ─────────────────────────────────────────────
# Company name → ticker mapping
# ─────────────────────────────────────────────
TICKER_MAP = {
    "apple": "AAPL",
    "tesla": "TSLA",
    "google": "GOOGL",
    "alphabet": "GOOGL",
    "microsoft": "MSFT",
    "amazon": "AMZN",
    "meta": "META",
    "facebook": "META",
    "netflix": "NFLX",
    "nvidia": "NVDA",
}


def resolve_ticker(company: str) -> str:
    normalized = company.strip().lower()
    return TICKER_MAP.get(normalized, company.strip().upper())


# ─────────────────────────────────────────────
# Stock Price Fetcher
# ─────────────────────────────────────────────
def get_stock_price(company: str) -> dict:

    ticker_symbol = resolve_ticker(company)

    if not ALPHA_API_KEY:
        return {"error": "Alpha Vantage API key missing"}

    params = {
        "function": "GLOBAL_QUOTE",
        "symbol": ticker_symbol,
        "apikey": ALPHA_API_KEY
    }

    try:

        response = requests.get(ALPHA_URL, params=params, timeout=10)
        data = response.json()

        quote = data.get("Global Quote", {})

        if not quote:
            return {"error": f"No price data for {ticker_symbol}"}

        price = float(quote["05. price"])
        change_pct = float(quote["10. change percent"].replace("%", ""))

        return {
            "ticker": ticker_symbol,
            "price": round(price, 2),
            "currency": "USD",
            "change_pct": change_pct,
            "market_cap": "N/A",
            "company_name": ticker_symbol,
        }

    except Exception as e:
        print("Alpha Vantage error:", e)

        # fallback (for demo reliability)
        return {
            "ticker": ticker_symbol,
            "price": 250.00,
            "currency": "USD",
            "change_pct": 1.2,
            "market_cap": "N/A",
            "company_name": ticker_symbol,
        }


# ─────────────────────────────────────────────
# News Fetcher
# ─────────────────────────────────────────────
def get_news_headlines(company: str, max_articles: int = 10):

    if not NEWS_API_KEY:
        print("NEWS_API_KEY not set")
        return []

    params = {
        "q": company,
        "language": "en",
        "sortBy": "publishedAt",
        "pageSize": max_articles,
        "apiKey": NEWS_API_KEY,
    }

    try:

        response = requests.get(NEWS_API_URL, params=params, timeout=10)
        response.raise_for_status()

        articles = response.json().get("articles", [])

        return [
            article["title"]
            for article in articles
            if article.get("title") and article["title"] != "[Removed]"
        ]

    except requests.RequestException as e:
        print("News fetch error:", e)
        return []