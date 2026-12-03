# Project 03 — LLM-Powered AI Assistant

A Python and FastAPI application demonstrating LLM integration,
conversation context, reusable prompts, structured extraction,
and streaming responses.

Built as part of my AI Engineering learning journey.

## Features

- OpenAI Responses API integration
- FastAPI endpoints with Pydantic validation
- Chat with caller-supplied conversation history
- General, explanation, and summarization prompt templates
- Structured customer-support ticket extraction
- Server-Sent Events (SSE) streaming
- Token-usage reporting for chat responses
- Basic timeout and API error handling

## Technology Stack

Python, FastAPI, Uvicorn, Pydantic, OpenAI Python SDK,
and python-dotenv.

## Project Files

| File | Responsibility |
|---|---|
| `api.py` | FastAPI application, startup/shutdown, and routes |
| `schemas.py` | Request and response models |
| `assistant_service.py` | Chat requests and conversation handling |
| `prompts.py` | Reusable instructions for each chat mode |
| `ticket_service.py` | Structured ticket extraction |
| `streaming_service.py` | Streaming events |
| `main.py` | Standalone terminal chatbot |

## Setup

Run commands from the folder containing `api.py`.

Create and activate a virtual environment:

```bash
python3 -m venv .venv
source .venv/bin/activate
```

Install dependencies:

```bash
python -m pip install fastapi "uvicorn[standard]" openai python-dotenv
```

Create a local `.env` file:

```dotenv
OPENAI_API_KEY=your_api_key_here
OPENAI_MODEL=gpt-4.1-mini
```

Use a model supported by your API account. API usage may incur charges.

Never commit your `.env` file or API key.

Start the development server:

```bash
python -m uvicorn api:app --reload
```

Open Swagger UI at http://127.0.0.1:8000/docs.

## Endpoints

| Method | Path | Purpose |
|---|---|---|
| GET | `/health` | Application liveness |
| POST | `/chat` | Chat response, usage, and updated history |
| POST | `/tickets/extract` | Extract structured ticket fields |
| POST | `/chat/stream` | Stream text and completion events |

### Chat

```json
{
  "message": "What is a database index?",
  "mode": "explain",
  "history": []
}
```

Supported modes: `general`, `explain`, and `summarize`.

For follow-up questions, send the previous response's `history`
array with the new message. The service returns at most the
latest 20 messages.

Conversation history is not stored in a database.

### Structured Extraction

Request:

```json
{
  "message": "My order ORD-1042 arrived with a broken bottle. Please replace it."
}
```

Example response:

```json
{
  "order_id": "ORD-1042",
  "category": "damaged_item",
  "summary": "The order arrived with a broken bottle.",
  "requested_action": "Replace the broken bottle."
}
```

Missing order IDs and requested actions are represented as `null`.
Summary wording may vary.

This endpoint extracts information; it does not save tickets,
issue refunds, or process replacements.

### Streaming

```bash
curl -N http://127.0.0.1:8000/chat/stream \
  -H "Content-Type: application/json" \
  -d '{
    "message": "Explain HTTP in simple terms.",
    "mode": "explain",
    "history": []
  }'
```

Events:

- `delta`: incremental text
- `done`: successful completion and token usage
- `error`: failure or incomplete generation

Clients should wait for `done` before treating an answer as complete.
The streaming endpoint does not return an updated history array.

## Request Flow

1. A client sends JSON to FastAPI.
2. Pydantic validates the request.
3. The service prepares instructions and input.
4. The SDK sends the request to the model API.
5. The application returns structured JSON or streaming events.

The API client is reused across requests. Conversation data is
supplied separately for each request.

## Current Status

Verified through manual requests:

- Basic model integration
- FastAPI chat and supplied conversation history
- Structured ticket extraction
- Streaming through a completion event

Remaining work:

- Verify the latest logging and chat retry changes
- Automated success/failure tests
- Model-output evaluation
- Deployment preparation

## Limitations

- Local learning application; not production-ready
- No authentication or per-user access controls
- No persistent conversation storage
- History is limited by message count, not a token budget
- Structured output validates shape, not factual correctness
- No RAG, external business tools, or autonomous actions
- `/health` does not verify provider connectivity or billing

## Concepts Practiced

LLM inference, context management, prompt templates,
structured outputs, asynchronous API calls, streaming,
validation, and error handling.