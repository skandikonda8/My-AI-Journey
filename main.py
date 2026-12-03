import os
from pathlib import Path

from dotenv import load_dotenv
from openai import APIError, OpenAI


INSTRUCTIONS = (
    "You are a helpful learning assistant. "
    "Use simple language and practical examples when useful. "
    "Keep answers under 150 words. "
    "Use the supplied conversation history to answer follow-up questions."
)


def main() -> None:
    env_path = Path(__file__).resolve().parent / ".env"
    load_dotenv(env_path)

    api_key = os.getenv("OPENAI_API_KEY")
    model = os.getenv("OPENAI_MODEL", "gpt-4.1-mini")

    if not api_key or api_key == "replace_with_your_actual_api_key":
        raise SystemExit("Add your actual API key to the .env file.")

    # This list stays alive while the program is running.
    history: list[dict[str, str]] = []

    print("Assistant ready.")
    print("Type 'exit' to stop or '/clear' to clear the history.\n")

    with OpenAI(
        api_key=api_key,
        timeout=30.0,
        max_retries=0,
    ) as client:

        while True:
            try:
                question = input("You: ").strip()
            except (KeyboardInterrupt, EOFError):
                print("\nGoodbye!")
                break

            if question.lower() == "exit":
                print("Goodbye!")
                break

            if question.lower() == "/clear":
                history.clear()
                print("Conversation history cleared.\n")
                continue

            if not question:
                continue

            user_message = {
                "role": "user",
                "content": question,
            }

            # Build the request without changing saved history yet.
            request_messages = history + [user_message]

            try:
                response = client.responses.create(
                    model=model,
                    instructions=INSTRUCTIONS,
                    input=request_messages,
                    max_output_tokens=400,
                    store=False,
                )
            except APIError as error:
                print(f"\nAPI request failed: {error}")
                print("This exchange was not saved. You can try again.\n")
                continue

            answer = response.output_text.strip()

            print("\nAssistant:")
            print(answer or "(No text returned.)")
            print(f"\nResponse status: {response.status}")

            if response.usage is not None:
                print(
                    "Tokens for this request: "
                    f"input={response.usage.input_tokens}, "
                    f"output={response.usage.output_tokens}, "
                    f"total={response.usage.total_tokens}"
                )

            # Save only completed exchanges with a text answer.
            if response.status == "completed" and answer:
                history.append(user_message)
                history.append(
                    {
                        "role": "assistant",
                        "content": answer,
                    }
                )
                print(f"Messages saved in memory: {len(history)}")
            else:
                print("This exchange was not saved to history.")
                if response.incomplete_details is not None:
                    print(f"Details: {response.incomplete_details}")

            print()


if __name__ == "__main__":
    main()