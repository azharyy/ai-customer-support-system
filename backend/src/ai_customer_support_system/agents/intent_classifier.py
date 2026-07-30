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
def classify_intent(message: str) -> IntentClassification:
    """
    Classify a customer message into one support intent.

    Processing order:

    1. Normalize the message.
    2. Check for an explicit human handoff request.
    3. Compare all other intent categories.
    4. Select the category with the most keyword matches.
    5. Use a general-question fallback when appropriate.
    6. Otherwise return UNKNOWN.
    """

    normalized_message = normalize_text(message)

    # An explicit human request overrides topic classification.
    handoff_keywords = INTENT_KEYWORDS[SupportIntent.HUMAN_HANDOFF]

    handoff_matches = find_keyword_matches(
        normalized_message,
        handoff_keywords,
    )

    if handoff_matches:
        return IntentClassification(
            intent=SupportIntent.HUMAN_HANDOFF,
            confidence=calculate_confidence(len(handoff_matches)),
            matched_keywords=handoff_matches,
        )

    best_intent = SupportIntent.UNKNOWN
    best_matches: tuple[str, ...] = ()

    for intent, keywords in INTENT_KEYWORDS.items():
        if intent == SupportIntent.HUMAN_HANDOFF:
            continue

        current_matches = find_keyword_matches(
            normalized_message,
            keywords,
        )

        # The category with more matching evidence becomes the current best.
        #
        # We intentionally use > rather than >= so dictionary order resolves
        # ties consistently.
        if len(current_matches) > len(best_matches):
            best_intent = intent
            best_matches = current_matches

    if best_matches:
        return IntentClassification(
            intent=best_intent,
            confidence=calculate_confidence(len(best_matches)),
            matched_keywords=best_matches,
        )

    # A question without known keywords is treated as a low-confidence FAQ.
    if "?" in message:
        return IntentClassification(
            intent=SupportIntent.GENERAL_FAQ,
            confidence=0.40,
        )

    return IntentClassification(
        intent=SupportIntent.UNKNOWN,
        confidence=0.20,
    )
def classify_intent(message: str) -> IntentClassification:
    """
    Classify a customer message into one support intent.

    Processing order:

    1. Normalize the message.
    2. Check for an explicit human handoff request.
    3. Compare all other intent categories.
    4. Select the category with the most keyword matches.
    5. Use a general-question fallback when appropriate.
    6. Otherwise return UNKNOWN.
    """

    normalized_message = normalize_text(message)

    # An explicit human request overrides topic classification.
    handoff_keywords = INTENT_KEYWORDS[SupportIntent.HUMAN_HANDOFF]

    handoff_matches = find_keyword_matches(
        normalized_message,
        handoff_keywords,
    )

    if handoff_matches:
        return IntentClassification(
            intent=SupportIntent.HUMAN_HANDOFF,
            confidence=calculate_confidence(len(handoff_matches)),
            matched_keywords=handoff_matches,
        )

    best_intent = SupportIntent.UNKNOWN
    best_matches: tuple[str, ...] = ()

    for intent, keywords in INTENT_KEYWORDS.items():
        if intent == SupportIntent.HUMAN_HANDOFF:
            continue

        current_matches = find_keyword_matches(
            normalized_message,
            keywords,
        )

        # The category with more matching evidence becomes the current best.
        #
        # We intentionally use > rather than >= so dictionary order resolves
        # ties consistently.
        if len(current_matches) > len(best_matches):
            best_intent = intent
            best_matches = current_matches

    if best_matches:
        return IntentClassification(
            intent=best_intent,
            confidence=calculate_confidence(len(best_matches)),
            matched_keywords=best_matches,
        )

    # A question without known keywords is treated as a low-confidence FAQ.
    if "?" in message:
        return IntentClassification(
            intent=SupportIntent.GENERAL_FAQ,
            confidence=0.40,
        )

    return IntentClassification(
        intent=SupportIntent.UNKNOWN,
        confidence=0.20,
    )