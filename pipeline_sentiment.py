# pipeline_sentiment.py
import json
import logging
import time
import pandas as pd

from finbert_analyzer import FinBERTAnalyzer
from gemini_analyzer import GeminiAnalyzer

# from gcloud_analyzer import GCloudAnalyzer

# Configure root logger
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
    handlers=[
        logging.FileHandler("sentiment_pipeline.log", encoding="utf-8"),
        logging.StreamHandler(),
    ],
)


def main():
    with open("articles.json", encoding="utf-8") as f:
        articles = json.load(f)

    finbert = FinBERTAnalyzer()
    gemini = GeminiAnalyzer()
    # gcloud = GCloudAnalyzer()

    results = []
    for i, art in enumerate(articles, 1):
        title = art.get("title", "")
        text = art.get("text", "")
        url = art.get("url", "")
        logging.info(f"Processing {i}/{len(articles)}: {title}")

        row = {
            "id": art.get("id", ""),
            "title": title,
            "url": url,
            # Custom tag field for manual review
            "Zohar's tag": "",
        }

        # FinBERT analysis
        fb = finbert.analyze(text)
        row["finbert_label"] = fb["label"]
        row["finbert_confidence"] = fb["confidence"]

        # Gemini GenAI analysis
        logging.info(" → Gemini call start")
        gg = gemini.analyze(title, text)
        logging.info(f" → Gemini returned {gg!r}")
        row["gemini_label"] = gg.get("label", "")
        row["gemini_confidence"] = gg.get("confidence", 0.0)

        # Optional Google Cloud NLP (currently disabled)
        # logging.info(" → GCloud call start")
        # gc = gcloud.analyze(text)
        # logging.info(f" → GCloud returned {gc!r}")
        # row["gcloud_label"]     = gc.get("label", None)
        # row["gcloud_score"]     = gc.get("score", None)
        # row["gcloud_magnitude"] = gc.get("magnitude", None)

        results.append(row)

        # Save partial results every 5 articles
        if i % 5 == 0:
            pd.DataFrame(results).to_excel("sentiment_partial.xlsx", index=False)
            logging.info("Saved partial results.")

        time.sleep(0.2)

    # Export final comparison
    pd.DataFrame(results).to_excel("sentiment_comparison.xlsx", index=False)
    logging.info("Exported final results.")


if __name__ == "__main__":
    main()
