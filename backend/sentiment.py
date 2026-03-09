"""
sentiment.py - News Sentiment Analysis Module
Uses HuggingFace Transformers to score financial news headlines.
"""

from transformers import pipeline

# ─────────────────────────────────────────────
# Load the sentiment pipeline once at import time
# (avoids reloading the model on every request)
# ─────────────────────────────────────────────
print("Loading sentiment model...")
_sentiment_pipeline = pipeline(
    "sentiment-analysis",
    model="distilbert-base-uncased-finetuned-sst-2-english",
    truncation=True,
    max_length=512,
)
print("Sentiment model ready.")


def analyze_headlines(headlines: list[str]) -> dict:
    """
    Run sentiment analysis across a list of news headlines.

    Each headline is scored as POSITIVE or NEGATIVE with a confidence value.
    A composite score is derived by averaging weighted label scores:
      - POSITIVE contribution: +confidence
      - NEGATIVE contribution: -confidence

    The final 'score' is normalised to [-1.0, +1.0].

    Args:
        headlines: List of raw news headline strings.

    Returns:
        dict with keys:
            score        float in [-1, 1]   (overall sentiment)
            label        str                ('POSITIVE', 'NEGATIVE', 'NEUTRAL')
            positive_pct int                (% of positive headlines)
            negative_pct int                (% of negative headlines)
            total        int                (number of headlines analysed)
            breakdown    list[dict]         (per-headline detail)
    """
    if not headlines:
        return {
            "score": 0.0,
            "label": "NEUTRAL",
            "positive_pct": 0,
            "negative_pct": 0,
            "total": 0,
            "breakdown": [],
        }

    # Truncate headlines to avoid token-limit issues
    safe_headlines = [h[:512] for h in headlines]

    results = _sentiment_pipeline(safe_headlines)

    breakdown = []
    weighted_sum = 0.0

    for headline, result in zip(headlines, results):
        label = result["label"]          # "POSITIVE" or "NEGATIVE"
        confidence = result["score"]     # 0.0 – 1.0

        weight = confidence if label == "POSITIVE" else -confidence
        weighted_sum += weight

        breakdown.append({
            "headline": headline,
            "label": label,
            "confidence": round(confidence, 4),
        })

    # Composite score normalised to [-1, 1]
    composite_score = round(weighted_sum / len(results), 4)

    # Count positive vs negative
    positive_count = sum(1 for r in results if r["label"] == "POSITIVE")
    negative_count = len(results) - positive_count
    total = len(results)

    # Determine overall label
    if composite_score > 0.15:
        overall_label = "POSITIVE"
    elif composite_score < -0.15:
        overall_label = "NEGATIVE"
    else:
        overall_label = "NEUTRAL"

    return {
        "score": composite_score,
        "label": overall_label,
        "positive_pct": round((positive_count / total) * 100),
        "negative_pct": round((negative_count / total) * 100),
        "total": total,
        "breakdown": breakdown,
    }
