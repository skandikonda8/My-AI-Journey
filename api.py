import os
from contextlib import asynccontextmanager
from pathlib import Path

from dotenv import load_dotenv
from fastapi import Depends, FastAPI, HTTPException, Request
from openai import (
    APIError,
    APITimeoutError,
    AsyncOpenAI,
    RateLimitError,
)

from assistant_service import AssistantService, IncompleteAnswerError
from schemas import (
    ChatRequest,
    ChatResponse,
    TicketData,
    TicketExtractRequest,
)
from ticket_service import TicketExtractionError, extract_ticket
from fastapi.responses import StreamingResponse
from streaming_service import stream_answer
import logging


@asynccontextmanager
async def lifespan(app: FastAPI):
    # Load configuration from the .env beside this file.
    env_path = Path(__file__).resolve().parent / ".env"
    load_dotenv(env_path)

    api_key = os.getenv("OPENAI_API_KEY")
    model = os.getenv("OPENAI_MODEL", "gpt-4.1-mini")

    if not api_key or api_key == "replace_with_your_actual_api_key":
        raise RuntimeError("Configure OPENAI_API_KEY in .env.")

    # Reuse this client while the server is running.
    async with AsyncOpenAI(
        api_key=api_key,
        timeout=30.0,
        max_retries=0,
    ) as client:
        app.state.assistant_service = AssistantService(
            client=client,
            model=model,
        )

        yield

    # The async context manager closes the client on shutdown.

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(name)s | %(message)s",
)
app = FastAPI(
    title="LLM Assistant API",
    lifespan=lifespan,
)


def get_assistant_service(request: Request) -> AssistantService:
    """Retrieve the service initialized during startup."""
    return request.app.state.assistant_service


@app.get("/health")
async def health():
    return {"status": "running"}


@app.post("/chat", response_model=ChatResponse)
async def chat(
    payload: ChatRequest,
    service: AssistantService = Depends(get_assistant_service),
):
    try:
        return await service.chat(payload)

    except APITimeoutError as error:
        raise HTTPException(
            status_code=504,
            detail="The model service timed out. Please try again.",
        ) from error

    except RateLimitError as error:
        raise HTTPException(
            status_code=503,
            detail=(
                "The model service is unavailable due to "
                "a rate or quota limit."
            ),
        ) from error

    except (APIError, IncompleteAnswerError) as error:
        raise HTTPException(
            status_code=502,
            detail="The model service could not complete the request.",
        ) from error


@app.post("/tickets/extract", response_model=TicketData)
async def extract_ticket_endpoint(
    payload: TicketExtractRequest,
    service: AssistantService = Depends(get_assistant_service),
):
    try:
        return await extract_ticket(
            client=service.client,
            model=service.model,
            message=payload.message,
        )

    except APITimeoutError as error:
        raise HTTPException(
            status_code=504,
            detail="The model service timed out.",
        ) from error

    except RateLimitError as error:
        raise HTTPException(
            status_code=503,
            detail="The model service hit a rate or quota limit.",
        ) from error

    except TicketExtractionError as error:
        raise HTTPException(
            status_code=502,
            detail=str(error),
        ) from error

    except APIError as error:
        raise HTTPException(
            status_code=502,
            detail="The model service could not process the request.",
        ) from error
    
@app.post("/chat/stream")
async def chat_stream(
    payload: ChatRequest,
    service: AssistantService = Depends(get_assistant_service),
):
    return StreamingResponse(
        stream_answer(
            client=service.client,
            model=service.model,
            payload=payload,
        ),
        media_type="text/event-stream",
        headers={
            "Cache-Control": "no-cache",
            "X-Accel-Buffering": "no",
        },
    )