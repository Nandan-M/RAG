
import os
from pathlib import Path

from dotenv import load_dotenv
from google import genai
from google.genai import types


PROJECT_ROOT = Path(__file__).resolve().parents[3]
ENV_FILE = PROJECT_ROOT / ".env"

load_dotenv(dotenv_path=ENV_FILE)


class GeminiClient:

    def __init__(self):

        self.api_key = os.getenv("GEMINI_API_KEY")

        self.model = os.getenv(
            "GEMINI_MODEL",
            "gemini-3.5-flash-lite"
        )

        if not self.api_key:
            raise ValueError(
                f"GEMINI_API_KEY is missing. "
                f"Expected environment file: {ENV_FILE}"
            )

        self.client = genai.Client(
            api_key=self.api_key
        )

        print(f"Gemini client initialized: {self.model}")

    def generate_response(
        self,
        system_prompt,
        user_prompt,
        temperature=0.2,
        max_tokens=2048
    ):

        if not user_prompt or not user_prompt.strip():
            raise ValueError("User prompt cannot be empty")

        try:

            response = self.client.models.generate_content(
                model=self.model,
                contents=user_prompt,
                config=types.GenerateContentConfig(
                    system_instruction=system_prompt,
                    temperature=temperature,
                    max_output_tokens=max_tokens
                )
            )

            answer = response.text

            if not answer or not answer.strip():
                raise ValueError(
                    "Gemini returned an empty response"
                )

            return answer.strip()

        except Exception as e:

            raise RuntimeError(
                f"Gemini API request failed: {str(e)}"
            ) from e
