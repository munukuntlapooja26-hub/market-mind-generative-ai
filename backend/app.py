"""
app.py - MarketMind Flask API Server
Entry point for the backend. Exposes the /analyze endpoint.
"""

from flask import Flask, request, jsonify
from flask_cors import CORS

from data import get_stock_price, get_news_headlines
from sentiment import analyze_headlines
from ai import generate_market_insight

app = Flask(__name__)
CORS(app)  # Allow cross-origin requests from the frontend


# ─────────────────────────────────────────────
# Health check
# ─────────────────────────────────────────────
@app.route("/", methods=["GET"])
def index():
    return jsonify({"status": "MarketMind API is running", "version": "1.0.0"})


# ─────────────────────────────────────────────
# Main analysis endpoint
# ─────────────────────────────────────────────
@app.route("/analyze", methods=["GET"])
def analyze():
    """
    Analyze a company's market sentiment and generate AI insights.

    Query params:
        company (str): Company name or ticker symbol. Example: ?company=Tesla

    Returns JSON:
        {
            "company":        str,
            "ticker":         str,
            "price":          float,
            "currency":       str,
            "change_pct":     float | null,
            "market_cap":     str,
            "sentiment": {
                "score":        float,
                "label":        str,
                "positive_pct": int,
                "negative_pct": int,
                "total":        int,
                "breakdown":    list
            },
            "insight":        str,
            "headlines":      list[str]
        }
    """
    company = request.args.get("company", "").strip()

    if not company:
        return jsonify({"error": "Missing 'company' query parameter."}), 400

    # ── 1. Fetch stock price ──────────────────────────────────────────────
    stock_data = get_stock_price(company)
    if "error" in stock_data:
        return jsonify({"error": stock_data["error"]}), 404

    # ── 2. Fetch news headlines ───────────────────────────────────────────
    headlines = get_news_headlines(company, max_articles=10)

    # ── 3. Run sentiment analysis ─────────────────────────────────────────
    sentiment = analyze_headlines(headlines)

    # ── 4. Generate AI insight ────────────────────────────────────────────
    insight = generate_market_insight(
        company=stock_data.get("company_name", company),
        ticker=stock_data["ticker"],
        price=stock_data["price"],
        change_pct=stock_data.get("change_pct"),
        sentiment_score=sentiment["score"],
        sentiment_label=sentiment["label"],
        positive_pct=sentiment["positive_pct"],
        negative_pct=sentiment["negative_pct"],
        sample_headlines=headlines[:5],
    )

    # ── 5. Build and return response ──────────────────────────────────────
    return jsonify({
        "company":    stock_data.get("company_name", company),
        "ticker":     stock_data["ticker"],
        "price":      stock_data["price"],
        "currency":   stock_data.get("currency", "USD"),
        "change_pct": stock_data.get("change_pct"),
        "market_cap": stock_data.get("market_cap", "N/A"),
        "sentiment":  sentiment,
        "insight":    insight,
        "headlines":  headlines,
    })


# ─────────────────────────────────────────────
# Run the server
# ─────────────────────────────────────────────
if __name__ == "__main__":
    print("Starting MarketMind API on http://localhost:5000")
    app.run(debug=True, host="0.0.0.0", port=5000)
