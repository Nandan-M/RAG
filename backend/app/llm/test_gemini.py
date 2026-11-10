
from backend.app.llm.gemini_client import GeminiClient


def main():

    client = GeminiClient()

    print("\nSending request to Gemini...")

    answer = client.generate_response(

        system_prompt="You are a helpful technical assistant.",

        user_prompt=(
            "Explain the expectations when building "
            "a Selenium automation framework."
        ),

        max_tokens=500
    )

    print("\n========== GEMINI RESPONSE ==========")

    print(answer)


if __name__ == "__main__":
    main()
