from dataclasses import dataclass

from ai_customer_support_system.agents.text_utils import (
    contains_phrase,
    normalize_text,
)
from ai_customer_support_system.conversation.models import SupportIntent


@dataclass(frozen=True, slots=True)
class IntentClassification:
    """
    Result produced by the rule-based intent classifier.

    dataclass generates the initializer and representation methods.

    frozen=True:
        Prevents this result from being modified after creation.

    slots=True:
        Prevents accidental new attributes and reduces instance overhead.
    """

    intent: SupportIntent
    confidence: float
    matched_keywords: tuple[str, ...] = ()


# Dictionary order also acts as a tie-breaking priority.
#
# Human handoff is first because an explicit request for a person should not
# be ignored even when the message also discusses an order or refund.
INTENT_KEYWORDS: dict[SupportIntent, tuple[str, ...]] = {
    SupportIntent.HUMAN_HANDOFF: (
        "human",
        "agent",
        "representative",
        "manager",
        "real person",
        "talk to someone",
    ),
    SupportIntent.ORDER_TRACKING: (
        "where is my order",
        "track my order",
        "track order",
        "tracking",
        "shipment",
        "shipped",
        "delivery",
        "package",
    ),
    SupportIntent.RETURNS_REFUNDS: (
        "return",
        "refund",
        "exchange",
        "send it back",
        "money back",
    ),
    SupportIntent.PRODUCT_ISSUE: (
        "broken",
        "damaged",
        "defective",
        "does not work",
        "doesn't work",
        "not working",
        "missing part",
        "wrong item",
    ),
    SupportIntent.BILLING: (
        "charged",
        "charge",
        "payment",
        "card",
        "invoice",
        "receipt",
        "billing",
    ),
    SupportIntent.GENERAL_FAQ: (
        "opening hours",
        "support hours",
        "shipping policy",
        "return policy",
        "contact support",
    ),
}


def find_keyword_matches(
    normalized_message: str,
    keywords: tuple[str, ...],
) -> tuple[str, ...]:
    """
    Return every configured keyword found in a normalized message.
    """

    return tuple(
        keyword
        for keyword in keywords
        if contains_phrase(normalized_message, keyword)
    )


def calculate_confidence(match_count: int) -> float:
    """
    Convert the number of keyword matches into a basic confidence score.

    One match starts at 0.70.
    Additional matches add confidence.
    The score is capped at 0.95 because rule-based matching is never certain.
    """

    return min(
        0.95,
        0.60 + (0.10 * match_count),
    )
