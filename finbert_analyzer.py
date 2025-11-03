# finbert_analyzer.py
from transformers import AutoTokenizer, AutoModelForSequenceClassification
import torch
import torch.nn.functional as F
from typing import Optional


class FinBERTAnalyzer:
    def __init__(
        self, model_name: str = "ProsusAI/finbert", device: Optional[str] = None
    ):
        # load model + tokenizer
        self.tokenizer = AutoTokenizer.from_pretrained(model_name)
        self.model = AutoModelForSequenceClassification.from_pretrained(model_name)

        # never pass None to .to()
        dev_str = device or ("cuda" if torch.cuda.is_available() else "cpu")
        self.device = torch.device(dev_str)
        self.model.to(self.device)

        self.labels = ["negative", "neutral", "positive"]

    def analyze(self, text: str) -> dict:
        inputs = self.tokenizer(
            text, return_tensors="pt", truncation=True, padding=True
        )
        inputs = {k: v.to(self.device) for k, v in inputs.items()}
        with torch.no_grad():
            outputs = self.model(**inputs)
            probs = F.softmax(outputs.logits, dim=-1)[0]
            idx = int(probs.argmax().item())
            return {"label": self.labels[idx], "confidence": float(probs[idx].item())}
