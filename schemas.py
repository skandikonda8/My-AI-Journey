from typing import Annotated, Literal

from pydantic import BaseModel, Field, StringConstraints


MessageText = Annotated[
    str,
    StringConstraints(
        strip_whitespace=True,
        min_length=1,
        max_length=4000,
    ),
]


class ChatMessage(BaseModel):
    role: Literal["user", "assistant"]
    content: MessageText


class ChatRequest(BaseModel):
    message: MessageText

    mode: Literal["general", "explain", "summarize"] = "general"

    history: list[ChatMessage] = Field(
        default_factory=list,
        max_length=20,
    )


class TokenUsage(BaseModel):
    input_tokens: int
    output_tokens: int
    total_tokens: int


class ChatResponse(BaseModel):
    answer: str
    model: str
    usage: TokenUsage | None
    history: list[ChatMessage]


class TicketExtractRequest(BaseModel):
    message: MessageText


class TicketData(BaseModel):
    order_id: str | None

    category: Literal[
        "damaged_item",
        "delivery_issue",
        "billing_issue",
        "other",
    ]

    summary: str
    requested_action: str | None