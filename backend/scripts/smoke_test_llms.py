from ai_customer_support_system.config import get_settings
from ai_customer_support_system.llm_gateway import (
    LLMRequest,
    ask_groq,
    ask_openai,
    has_secret,
)


def main() -> None:
    """
    Manually verify that OpenAI and Groq are reachable.

    This script calls real external APIs.
    Do not run it repeatedly unless you intend to use API credits.
    """

    settings = get_settings()

    request = LLMRequest(
        user_message=(
            "A customer asks: 'Where is my order?' "
            "Reply with one short sentence explaining what information is needed."
        )
    )

    if not has_secret(settings.openai_api_key):
        print("Skipping OpenAI: OPENAI_API_KEY is missing or blank.")
    else:
        openai_response = ask_openai(request)
        print("\n--- OpenAI response ---")
        print(f"Model: {openai_response.model}")
        print(openai_response.text)

    if not has_secret(settings.groq_api_key):
        print("Skipping Groq: GROQ_API_KEY is missing or blank.")
    else:
        groq_response = ask_groq(request)
        print("\n--- Groq response ---")
        print(f"Model: {groq_response.model}")
        print(groq_response.text)


if __name__ == "__main__":
    main()