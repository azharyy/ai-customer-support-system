from dataclasses import dataclass

from ai_customer_support_system.agents.text_utils import (
    contains_phrase,
    normalize_text,
)
from ai_customer_support_system.conversation.models import Sentiment

