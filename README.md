# AI Python Sprint

A small Python project for experimenting with AI application patterns. The current example asynchronously sends test failure logs to an LLM and asks it to return structured triage results.

## What the triage example does

`src/ai_python_sprint/triage_async.py`:

1. Defines a Pydantic schema for the response: `area`, `confidence_percentage`, `suggested_fix`, and `is_flaky`.
2. Sends each sample log to the configured model using an async OpenAI client.
3. Runs the requests concurrently and prints each parsed result. If a request fails, it prints the exception for that log and continues with the other results.

The model's triage is a suggestion based on the log text; it does not verify the root cause or apply the suggested fix.

## Requirements

- Python 3.15 or later
- [uv](https://docs.astral.sh/uv/)
- An OpenAI API key, or a compatible local Ollama service

## Setup

Install the project dependencies:

```powershell
uv sync
```

Create a `.env` file in the project root. For OpenAI, set:

```dotenv
OPENAI_API_KEY=your_api_key
OPENAI_MODEL=gpt-6-luna
```

`OPENAI_MODEL` is optional; the script defaults to `gpt-6-luna` when it is not set. Keep the `.env` file private and do not commit API keys.

## Run the example

```powershell
uv run python src/ai_python_sprint/triage_async.py
```

The script currently includes sample locator timeout, checkout gateway, and expired JWT logs. It prints each log and its parsed triage result.

## Use local Ollama

The client setup includes a commented local server URL. To use Ollama, uncomment the `base_url` line in `triage_async.py` and set `OPENAI_MODEL` in `.env` to a model available in your Ollama installation, for example:

```dotenv
OPENAI_API_KEY=ollama
OPENAI_MODEL=llama3.2
```

The Ollama service must be running and expose its OpenAI-compatible API at `http://localhost:11434/v1`.
