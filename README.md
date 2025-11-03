# 🤖 AI-Based Sentiment Analysis

A comparative framework for analyzing and evaluating **financial news sentiment** using AI models such as **FinBERT** and **Gemini 2.0 (Vertex AI)**.
The project integrates **data scraping**, **LLM-based classification**, and **manual labeling** to determine which model provides the most accurate sentiment predictions for real-world financial texts.

---

## 🧭 Overview

This project aims to explore how different AI models interpret the tone of financial news.
It automatically collects recent articles, analyzes each one’s sentiment (positive, neutral, negative), and compares results across models.

Currently, the system is in the **manual labeling and evaluation phase**, where human annotations are used to measure model accuracy and identify edge cases.

---

## 🧩 Architecture

```text
Web Scraper (Investing.com)
        ↓
Cleaned Dataset (articles.json)
        ↓
FinBERT Analyzer   ←→   Gemini Analyzer (LLM)
        ↓
Comparison & Evaluation (Excel + Logs)
        ↓
Manual Tagging (Human Ground Truth)
```

---

## ⚙️ Key Components

| Module                    | Description                                                                                        |
| ------------------------- | -------------------------------------------------------------------------------------------------- |
| **scraper.py**            | Uses Selenium + BeautifulSoup + Trafilatura to extract full articles from Investing.com.           |
| **finbert_analyzer.py**   | Applies FinBERT (domain-specific transformer) for financial sentiment classification.              |
| **gemini_analyzer.py**    | Uses Google Vertex AI (Gemini 2.0) for LLM-based sentiment evaluation with structured JSON output. |
| **prompt_builder.py**     | Generates standardized prompts for consistent LLM responses.                                       |
| **pipeline_sentiment.py** | Orchestrates the full pipeline, runs models, and exports comparison results to Excel.              |

---

## 🧠 Models Used

| Model          | Type                                 | Description                                                                            |
| -------------- | ------------------------------------ | -------------------------------------------------------------------------------------- |
| **FinBERT**    | Transformer (ProsusAI/finbert)       | Financial domain-specific model trained on market-related text.                        |
| **Gemini 2.0** | Large Language Model (Vertex AI SDK) | General-purpose LLM capable of nuanced sentiment interpretation and structured output. |

---

## 📊 Example Output

| Title                                     | FinBERT Label | Gemini Label | FinBERT Confidence | Gemini Confidence |
| ----------------------------------------- | ------------- | ------------ | ------------------ | ----------------- |
| “Fed cuts rates by 0.25%”                 | positive      | positive     | 0.92               | 0.88              |
| “Tech layoffs expand amid weak Q4”        | negative      | negative     | 0.94               | 0.90              |
| “Oil prices stabilize after OPEC meeting” | neutral       | positive     | 0.73               | 0.65              |

---

## 🧪 Current Stage

- ✅ Data scraping and preprocessing
- ✅ Model integration (FinBERT + Gemini 2.0)
- 🔄 **Manual labeling ongoing** (building ground truth set)
- 🔜 Performance evaluation (accuracy, precision, confusion matrix)

---

## 💡 Future Work

- Aggregate per-article results into **daily sentiment summaries**
- Add more AI models (Claude, GPT-4, Mistral, etc.)
- Create an interactive dashboard for visualizing sentiment trends
- Explore fine-tuning FinBERT on recent market data

---

## 🧰 Tech Stack

**Languages & Libraries**

- Python 3.10
- Transformers (Hugging Face)
- Vertex AI / Google GenAI SDK
- Pandas, NumPy, Matplotlib
- Selenium, BeautifulSoup, Trafilatura
- Logging, dotenv, Excel Export

**Environment**

- Tested on Windows 11
- Supports GPU acceleration (CUDA) for FinBERT inference

---

## 🧑‍💻 Author

**Mevaser Zehoray**
B.Sc. Computer Science & Big Data
AI & Data Engineer • Research-Oriented Developer

📧 [mevaser1995@gmail.com](mailto:mevaser1995@gmail.com)
🔗 [LinkedIn](https://www.linkedin.com/in/mevaser-zehoray/)
💻 [GitHub](https://github.com/mevaser)

---

## 🏁 Summary

**AI-Based Sentiment Analysis** is a hybrid research–engineering project that bridges classic NLP and modern LLMs.
It provides a controlled environment for **evaluating AI model performance on real financial text**, combining automation, analysis, and human validation to produce meaningful insights into how language models understand market tone.
