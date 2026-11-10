
import os

from dotenv import load_dotenv
from openai import OpenAI


load_dotenv()


class NVIDIAClient:

    def __init__(self):

        self.api_key = os.getenv("NVIDIA_API_KEY")

        self.base_url = os.getenv(
            "NVIDIA_BASE_URL",
            "https://integrate.api.nvidia.com/v1"
        )

        self.model = os.getenv("NVIDIA_MODEL")

        if not self.api_key:
            raise ValueError("NVIDIA_API_KEY is missing")

        if not self.model:
            raise ValueError("NVIDIA_MODEL is missing")

        self.client = OpenAI(
            base_url=self.base_url,
            api_key=self.api_key,
            timeout=60.0,
            max_retries=1
        )

    def generate_response(
        self,
        system_prompt,
        user_prompt,
        temperature=0.2,
        max_tokens=1024
    ):

        response = self.client.chat.completions.create(
            model=self.model,

            messages=[
                {
                    "role": "system",
                    "content": system_prompt
                },
                {
                    "role": "user",
                    "content": user_prompt
                }
            ],

            temperature=temperature,
            max_tokens=max_tokens
        )

        return response.choices[0].message.content
