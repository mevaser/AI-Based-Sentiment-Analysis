# gcloud_analyzer.py
import logging
from google.cloud import language_v1
from google.auth.exceptions import DefaultCredentialsError


class GCloudAnalyzer:
    """
    Wrapper for Google Cloud Natural Language API sentiment analysis.
    Handles missing Application Default Credentials gracefully.
    """

    def __init__(self):
        try:
            self.client = language_v1.LanguageServiceClient()
            logging.info("Initialized Google Cloud NLP client.")
        except DefaultCredentialsError as e:
            logging.warning(
                "Google Cloud credentials not found, NLP analysis will be skipped: %s",
                e,
            )
            self.client = None

    def analyze(self, text: str) -> dict:
        """
        Analyze sentiment using Google Cloud NLP. Returns a dict with:
          - 'label': one of 'positive','neutral','negative' or None if unavailable
          - 'score': float sentiment score or None
          - 'magnitude': float magnitude or None
        """
        if not self.client:
            logging.debug("Skipping Google Cloud NLP sentiment (no client).")
            return {"label": None, "score": None, "magnitude": None}

        document = language_v1.Document(
            content=text, type_=language_v1.Document.Type.PLAIN_TEXT
        )
        try:
            response = self.client.analyze_sentiment(request={"document": document})
            score = response.document_sentiment.score
            magnitude = response.document_sentiment.magnitude
            if score >= 0.2:
                label = "positive"
            elif score <= -0.2:
                label = "negative"
            else:
                label = "neutral"
            return {"label": label, "score": score, "magnitude": magnitude}
        except Exception as e:
            logging.error("Google Cloud NLP analyze_sentiment error: %s", e)
            return {"label": None, "score": None, "magnitude": None}
