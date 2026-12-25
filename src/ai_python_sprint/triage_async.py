import asyncio
import os
from typing import Literal
from dotenv import load_dotenv
from openai import AsyncOpenAI
from pydantic import BaseModel, Field

load_dotenv()
# 1. Define strict output schema (TS interface equivalent)
class FailureTriage(BaseModel):
    area: Literal["Network", "UI_Locator", "Auth", "Backend_500"] = Field(
        description="Root cause category of the test failure"
    )
    # confidence_percentage: float = Field(ge=0.0, le=1.0, description="Confidence score 0 to 1")
    confidence_percentage: float = Field(
        description="Confidence score 0 to 1"
    )
    suggested_fix: str = Field(description="Actionable 1-sentence engineering fix")
    is_flaky: bool = Field(description="Whether the failure is likely due to test flakiness")

# 2. Initialize Async OpenAI client
client = AsyncOpenAI(
    api_key=os.getenv("OPENAI_API_KEY", "ollama"),
    # Uncomment the next line if running locally with Ollama instead of OpenAI:
    # base_url="http://localhost:11434/v1",
)

# 3. Async function calling the LLM with Structured Outputs
async def analyze_log(log_snippet: str) -> FailureTriage | Exception:
    try:
        response = await client.beta.chat.completions.parse(
            model=os.getenv("OPENAI_MODEL", "gpt-6-luna"),  # Or "llama3.2" if using local Ollama
            messages=[
                {"role": "system", "content": "You are a Principal QA Triage AI."},
                {"role": "user", "content": f"Analyze this failure log:\n{log_snippet}"},
            ],
            response_format=FailureTriage,  # Enforces Pydantic JSON schema
        )
        parsed = response.choices[0].message.parsed
        if parsed is None:
            raise ValueError("The model did not return a valid FailureTriage response")
        return parsed
    except Exception as e:
        return e

# 4. Run multiple LLM calls concurrently (Promise.all equivalent)
async def main():
    logs = [
        "TimeoutError: locator.click: Timeout 30000ms exceeded waiting for #submit-btn",
        "HTTPError: 502 Bad Gateway on POST /api/v2/checkout",
        "ExpiredJWTTokenError: JWT token has expired for user session",
    ]
    results = await asyncio.gather(*(analyze_log(log) for log in logs))

    for log, triage in zip(logs, results):
        print(f"\nLog: {log[:45]}...")
        if isinstance(triage, Exception):
            print(f"Triage failed: {triage}")
        else:
            print(f"Parsed Pydantic Object -> {triage.model_dump_json(indent=2)}")

if __name__ == "__main__":
    asyncio.run(main())
