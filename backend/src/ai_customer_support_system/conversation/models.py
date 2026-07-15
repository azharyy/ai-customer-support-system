from datetime import datetime, timezone
from enum import Enum

from pydantic import BaseModel, ConfigDict, Field


def utc_now() -> datetime:
    """
    Return the current time as a timezone-aware UTC datetime.

    Backend systems should store timestamps in UTC so different servers,
    customers, and support agents do not introduce timezone ambiguity.
    """
    return datetime.now(timezone.utc)

class SupportIntent(str, Enum):
    """
    Supported categories of customer requests.

    Inheriting from both str and Enum means:
    - Python treats these as controlled enum values.
    - FastAPI and Pydantic serialize them as ordinary JSON strings.
    """
    ORDER_TRACKING = "order_tracking"
    RETURNS_REFUNDS = "returns_refunds"
    PRODUCT_ISSUE = "product_issue"
    BILLING = "billing"
    HUMAN_HANDOFF = "human_handoff"
    GENERAL_FAQ = "general_faq"
    UNKNOWN = "unknown"

class Sentiment(str, Enum):

    """
    Supported customer sentiment categories.

    These values will later help the escalation agent decide whether a
    conversation requires human attention.
    """

    CALM = "calm"
    CONFUSED = "confused"
    FRUSTRATED = "frustrated"
    URGENT = "urgent"


class ChatRole(str, Enum):
    """
    Identifies who produced a message in the conversation history.
    """

    CUSTOMER = "customer"
    ASSISTANT = "assistant"

class ChatTurnRequest(BaseModel):
    """
    Data accepted from the frontend for one customer message.

    FastAPI will automatically validate incoming JSON against this model.
    """

    # Model-wide behavior:
    #
    # extra="forbid":
    # Reject JSON fields that the API does not recognize.
    #
    # str_strip_whitespace=True:
    # Remove spaces around incoming string values before validation.
    #
    # json_schema_extra:
    # Add an example to the generated FastAPI documentation.
    model_config = ConfigDict(
        extra="forbid",
        str_strip_whitespace=True,
        json_schema_extra={
            "examples": [
                {
                    "conversation_id": None,
                    "customer_id": "customer_123",
                    "message": (
                        "Where is my order? "
                        "The tracking link is not working."
                    ),
                }
            ]
        },
    )

    conversation_id: str | None = Field(
        default=None,
        min_length=1,
        max_length=100,
        description=(
            "Existing conversation ID. If omitted, the backend creates one."
        ),
    )

    customer_id: str | None = Field(
        default=None,
        max_length=100,
        min_length=1,
        description="Optional identifier for the customer.",
    )

    message: str = Field(
        min_length=1,
        max_length=2000,
        description="The customer's current message.",
    )

class ChatMessage(BaseModel):
    """
    One message stored in the conversation history.
    """
    model_config = ConfigDict(str_strip_whitespace=True)

    role: ChatRole

    content: str = Field(
        min_length=1,
        max_length=4000,
    )

    # default_factory calls utc_now separately for every ChatMessage.
    # It does not calculate the timestamp when Python first imports this file.
    created_at: datetime = Field(default_factory=utc_now)
class ConversationState(BaseModel):
    """
    Current state of one customer conversation.

    This state will initially be held in memory. A later stage will move it
    into LangGraph persistence.
    """

    conversation_id: str
    customer_id: str | None = None

    # ge=0 means the value must be greater than or equal to zero.
    turn_count: int = Field(default=0, ge=0)

    # default_factory creates a separate list for every conversation.
    #
    # Using one shared list as a class-level default could allow state from
    # one conversation to leak into another.
    messages: list[ChatMessage] = Field(default_factory=list)

    last_intent: SupportIntent = SupportIntent.UNKNOWN
    last_sentiment: Sentiment = Sentiment.CALM

    escalation_required: bool = False
    escalation_reasons: list[str] = Field(default_factory=list)
class ChatTurnResponse(BaseModel):
    """
    Structured response that the future POST /chat/turn route will return.
    """

    conversation_id: str
    reply: str

    intent: SupportIntent

    # Confidence values must stay between zero and one.
    intent_confidence: float = Field(ge=0.0, le=1.0)

    sentiment: Sentiment
    sentiment_confidence: float = Field(ge=0.0, le=1.0)

    escalation_required: bool
    escalation_reasons: list[str]

    history_length: int = Field(ge=0)