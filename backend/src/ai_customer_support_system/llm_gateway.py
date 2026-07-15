from dataclasses import dataclass
from functools import lru_cache
from typing import Literal

from groq import Groq
from openai import OpenAI
from pydantic import SecretStr

from ai_customer_support_system.config import get_settings


# This type restricts provider names to exactly "openai" or "groq".
# A type checker can catch mistakes like "OpenAI", "groq-api", or "anthropic".
LLMProvider = Literal["openai", "groq"]


@dataclass(frozen=True, slots=True)
class LLMRequest:
    """
    Data object for one model request.

    dataclass automatically creates the __init__ method for us.

    frozen=True:
        prevents accidental mutation after creation.

    slots=True:
        prevents accidental new attributes and uses memory more efficiently.
    """

    # The customer's message or the internal agent prompt.
    user_message: str

    # The instruction given to the model.
    # This has a default value, so callers can omit it for simple calls.
    system_message: str = (
        "You are a professional customer support assistant. "
        "Give concise, factual, safe support guidance."
    )


@dataclass(frozen=True, slots=True)
class LLMResponse:
    """
    Standard response object returned by this gateway.

    OpenAI and Groq return different SDK response objects.
    The rest of our app should receive one consistent shape.
    """

    provider: LLMProvider
    model: str
    text: str


class MissingAPIKeyError(RuntimeError):
    """
    Raised when code tries to use a provider but its API key is missing.
    """


def has_secret(secret: SecretStr | None) -> bool:
    """
    Return True only when a secret exists and is not blank.

    We use this in scripts so they can skip providers whose keys are missing.
    """

    return secret is not None and bool(secret.get_secret_value().strip())


def _require_secret(secret: SecretStr | None, env_var_name: str) -> str:
    """
    Convert a SecretStr into a normal string only when an SDK client needs it.

    The API clients eventually need a plain string.
    Until then, we keep keys wrapped in SecretStr.
    """

    if secret is None:
        raise MissingAPIKeyError(
            f"{env_var_name} is missing. Add it to backend/.env."
        )

    value = secret.get_secret_value().strip()

    if not value:
        raise MissingAPIKeyError(
            f"{env_var_name} is blank. Add it to backend/.env."
        )

    return value


@lru_cache
def get_openai_client() -> OpenAI:
    """
    Create and cache the OpenAI client.

    This function avoids a class and therefore avoids self.
    lru_cache means the client is created once and reused.
    """

    settings = get_settings()

    return OpenAI(
        api_key=_require_secret(
            settings.openai_api_key,
            "OPENAI_API_KEY",
        )
    )


@lru_cache
def get_groq_client() -> Groq:
    """
    Create and cache the Groq client.

    This mirrors get_openai_client so provider setup is consistent.
    """

    settings = get_settings()

    return Groq(
        api_key=_require_secret(
            settings.groq_api_key,
            "GROQ_API_KEY",
        )
    )


def ask_openai(request: LLMRequest) -> LLMResponse:
    """
    Send one request to OpenAI.

    We use OpenAI's Responses API through client.responses.create(...).
    """

    settings = get_settings()

    response = get_openai_client().responses.create(
        model=settings.openai_model,
        instructions=request.system_message,
        input=request.user_message,
    )

    return LLMResponse(
        provider="openai",
        model=settings.openai_model,
        text=response.output_text or "",
    )


def ask_groq(request: LLMRequest) -> LLMResponse:
    """
    Send one request to Groq.

    Groq's Python SDK uses chat.completions.create(...) for chat-style messages.
    """

    settings = get_settings()

    completion = get_groq_client().chat.completions.create(
        model=settings.groq_model,
        messages=[
            {
                "role": "system",
                "content": request.system_message,
            },
            {
                "role": "user",
                "content": request.user_message,
            },
        ],
    )

    message = completion.choices[0].message.content or ""

    return LLMResponse(
        provider="groq",
        model=settings.groq_model,
        text=message,
    )