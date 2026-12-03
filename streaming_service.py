import json
from collections.abc import AsyncIterator

from openai import APIError, AsyncOpenAI

from prompts import build_instructions
from schemas import ChatRequest


def format_event(event_name: str, data: dict) -> str:
    """Format one Server-Sent Event."""
    return (
        f"event: {event_name}\n"
        f"data: {json.dumps(data)}\n\n"
    )


async def stream_answer(
    client: AsyncOpenAI,
    model: str,
    payload: ChatRequest,
) -> AsyncIterator[str]:
    messages = [
        message.model_dump()
        for message in payload.history
    ]

    messages.append(
        {
            "role": "user",
            "content": payload.message,
        }
    )

    try:
        stream = await client.responses.create(
            model=model,
            instructions=build_instructions(payload.mode),
            input=messages,
            max_output_tokens=600,
            store=False,
            stream=True,
        )

        async with stream:
            async for event in stream:
                if event.type == "response.output_text.delta":
                    yield format_event(
                        "delta",
                        {"text": event.delta},
                    )

                elif event.type == "response.refusal.delta":
                    yield format_event(
                        "error",
                        {"message": "The model declined this request."},
                    )
                    return

                elif event.type == "response.completed":
                    usage = event.response.usage

                    yield format_event(
                        "done",
                        {
                            "status": "completed",
                            "usage": (
                                {
                                    "input_tokens": usage.input_tokens,
                                    "output_tokens": usage.output_tokens,
                                    "total_tokens": usage.total_tokens,
                                }
                                if usage is not None
                                else None
                            ),
                        },
                    )
                    return

                elif event.type in {
                    "response.failed",
                    "response.incomplete",
                    "error",
                }:
                    yield format_event(
                        "error",
                        {
                            "message": (
                                "The model could not complete the answer."
                            )
                        },
                    )
                    return

        yield format_event(
            "error",
            {"message": "The stream ended before completion."},
        )

    except APIError:
        yield format_event(
            "error",
            {"message": "The model service request failed."},
        )