from dataclasses import dataclass

from ai_customer_support_system.agents.text_utils import (
    contains_phrase,
    normalize_text,
)
from ai_customer_support_system.conversation.models import Sentiment



@dataclass(frozen=True, slots=True)
class SentimentAnalysis:
    """
    Result produced by the rule-based sentiment analyzer.
    """

    sentiment: Sentiment
    confidence: float
    matched_keywords: tuple[str, ...] = ()

