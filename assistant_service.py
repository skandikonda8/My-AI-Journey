import logging
import time

from openai import APIError, AsyncOpenAI

from prompts import build_instructions
from schemas import (
    ChatMessage,
    ChatRequest,
    ChatResponse,
    TokenUsage,
)


logger = logging.getLogger(__name__)


class IncompleteAnswerError(Exception):
    """The model did not return a completed text answer."""


class AssistantService:
    def __init__(self, client: AsyncOpenAI, model: str) -> None:
        self.client = client
        self.model = model

    async def chat(self, request: ChatRequest) -> ChatResponse:
        user_message = ChatMessage(
            role="user",
            content=request.message,
        )

        messages = [*request.history, user_message]
        instructions = build_instructions(request.mode)

        logger.info(
            "chat_started model=%s mode=%s message_count=%d",
            self.model,
            request.mode,
            len(messages),
        )

        started_at = time.perf_counter()

        try:
            # Override retries for this normal chat operation only.
            response = await self.client.with_options(
                max_retries=2,
            ).responses.create(
                model=self.model,
                instructions=instructions,
                input=[
                    message.model_dump()
                    for message in messages
                ],
                max_output_tokens=600,
                store=False,
            )

        except APIError as error:
            duration = time.perf_counter() - started_at

            logger.error(
                "chat_failed error_type=%s duration_seconds=%.2f "
                "request_id=%s",
                type(error).__name__,
                duration,
                getattr(error, "request_id", None),
            )

            # Let api.py translate the error into an HTTP response.
            raise

        duration = time.perf_counter() - started_at
        answer = response.output_text.strip()

        if response.status != "completed" or not answer:
            logger.warning(
                "chat_incomplete status=%s duration_seconds=%.2f "
                "response_id=%s",
                response.status,
                duration,
                response.id,
            )

            raise IncompleteAnswerError(
                "The model did not return a completed text answer."
            )

        usage = None

        if response.usage is not None:
            usage = TokenUsage(
                input_tokens=response.usage.input_tokens,
                output_tokens=response.usage.output_tokens,
                total_tokens=response.usage.total_tokens,
            )

        logger.info(
            "chat_completed duration_seconds=%.2f "
            "input_tokens=%s output_tokens=%s request_id=%s",
            duration,
            usage.input_tokens if usage is not None else None,
            usage.output_tokens if usage is not None else None,
            getattr(response, "_request_id", None),
        )

        updated_history = [
            *messages,
            ChatMessage(
                role="assistant",
                content=answer,
            ),
        ]

        return ChatResponse(
            answer=answer,
            model=response.model,
            usage=usage,
            history=updated_history[-20:],
        )