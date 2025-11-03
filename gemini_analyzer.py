# gemini_analyzer.py
import os
import json
import logging
from dotenv import load_dotenv
from google import genai
from google.genai import types
from prompt_builder import PromptBuilder

# Load environment variables from .env
load_dotenv()

class GeminiAnalyzer:
    """
    Wrapper for the Google GenAI (Gemini) API sentiment analysis.
    """
    def __init__(
        self,
        # IMPORTANT: Use the exact model name you are using in the console.
        # If it's "gemini-2.0-flash-001", use that.
        # The "build with code" output might show "-lite-001", but use what's active.
        model: str = "gemini-2.0-flash-001", # Or "gemini-2.0-flash-lite-001" if that's what you verified
        project_id: str = os.getenv("GCP_PROJECT", "gen-lang-client-0477899897"),
        # Use a specific region like "us-central1" for Vertex AI models if "global" doesn't work consistently.
        location: str = os.getenv("GCP_LOCATION", "us-central1")
    ):
        self.model = model
        # Initialize GenAI client
        try:
            self.client = genai.Client(
                vertexai=True,
                project=project_id,
                location=location
            )
            logging.info("Initialized Gemini GenAI client (project=%s, location=%s)", project_id, location)
        except Exception as e:
            logging.error("Failed to initialize Gemini client: %s", e)
            raise

    def analyze(self, title: str, text: str) -> dict:
        # Your prompt_builder should construct the full user instruction,
        # exactly as you've defined in the console (e.g., "You will be provided with... Title: {title}\nArticle: {text}").
        prompt_text = PromptBuilder.build(title, text)
        logging.debug(f"[Gemini] prompt:\n{prompt_text}")

        # Configure generation with structured output and safety settings
        config = types.GenerateContentConfig(
            temperature=0.3,
            top_p=1,
            max_output_tokens=512, # Keep this reasonable for short JSON
            response_mime_type="application/json",
            response_schema={
                "type": "object", # Use lowercase 'object' for JSON Schema spec compliance
                "properties": {
                    "label": {"type": "string"}, # Use lowercase 'string'
                    "confidence": {"type": "number", "format": "float", "minimum": 0, "maximum": 1} # Use lowercase 'number'
                },
                "required": ["label", "confidence"]
            },
            # System instruction moved here from the 'build with code' output
            system_instruction=[
                types.Part.from_text(text="i want to analyze sentiment of financial news")
            ],
            # Add safety settings from the 'build with code' output
            safety_settings = [
                types.SafetySetting(category=types.HarmCategory.HARM_CATEGORY_HATE_SPEECH, threshold=types.HarmBlockThreshold.OFF),
                types.SafetySetting(category=types.HarmCategory.HARM_CATEGORY_DANGEROUS_CONTENT, threshold=types.HarmBlockThreshold.OFF),
                types.SafetySetting(category=types.HarmCategory.HARM_CATEGORY_SEXUALLY_EXPLICIT, threshold=types.HarmBlockThreshold.OFF),
                types.SafetySetting(category=types.HarmCategory.HARM_CATEGORY_HARASSMENT, threshold=types.HarmBlockThreshold.OFF)
            ],
        )

        result_text = ""
        try:
            # Pass the prompt text directly as contents
            for chunk in self.client.models.generate_content_stream(
                model=self.model,
                contents=prompt_text,
                config=config,
            ):
                if chunk.text is not None:
                    result_text += chunk.text
        except Exception as e:
            logging.error("[Gemini] generation error: %s", e)
            return {"label": "", "confidence": 0.0}

        # Parse JSON
        try:
            data = json.loads(result_text)
            return {
                "label": data.get("label", ""),
                "confidence": float(data.get("confidence", 0.0))
            }
        except Exception as e:
            logging.error("[Gemini] JSON parse error: %s", e)
            return {"label": "", "confidence": 0.0}