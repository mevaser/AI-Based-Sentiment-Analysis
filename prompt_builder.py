# prompt_builder.py
from typing import List

class PromptBuilder:
    """
    Build a standardized prompt including title and text,
    matching the format expected by the Gemini GenAI API.
    """
    @staticmethod
    def build(title: str, text: str) -> str:
        return (
            "You will be provided with a title and an article. "
            "Classify the sentiment of the article. "
            "Respond ONLY with a JSON object with two keys: "
            "'label' (one of 'positive','neutral','negative') and 'confidence' (float 0–1).\n"
            f"Title: {title}\n"
            f"Article: {text}"
        )

