import logging

import httpx

from config import OLLAMA_BASE_URL, OLLAMA_MODEL

logger = logging.getLogger(__name__)


async def check_ollama_available() -> bool:
    try:
        async with httpx.AsyncClient(timeout=3.0) as client:
            response = await client.get(f"{OLLAMA_BASE_URL}/api/tags")
            return response.status_code == 200
    except Exception:
        return False


def _build_prompt(question: str, context: str) -> str:
    return f"""You are a business intelligence analyst specializing in customer feedback analysis.
Use ONLY the provided analytics context to answer questions.
Be concise, actionable, and data-driven.
If the context lacks data for a question, say so clearly.

Analytics Context:
{context}

User Question: {question}

Provide actionable business insights based on the data above."""


async def ask_mistral(question: str, context: str) -> tuple[str, bool]:
    available = await check_ollama_available()
    if not available:
        return (
            "Ollama is not running. Please install Ollama and run `ollama pull mistral` "
            "to enable AI-powered insights. The rest of the application continues to work normally.",
            False,
        )

    prompt = _build_prompt(question, context)

    try:
        from langchain_community.llms import Ollama

        llm = Ollama(
            model=OLLAMA_MODEL,
            base_url=OLLAMA_BASE_URL,
            temperature=0.3,
        )
        answer = llm.invoke(prompt)
        if answer and str(answer).strip():
            return str(answer).strip(), True
    except Exception as exc:
        logger.warning("LangChain Ollama failed, trying direct API: %s", exc)

    try:
        async with httpx.AsyncClient(timeout=120.0) as client:
            response = await client.post(
                f"{OLLAMA_BASE_URL}/api/generate",
                json={
                    "model": OLLAMA_MODEL,
                    "prompt": prompt,
                    "stream": False,
                },
            )
            if response.status_code != 200:
                return (
                    f"Ollama returned status {response.status_code}. "
                    "Ensure Mistral is installed: ollama pull mistral",
                    False,
                )
            data = response.json()
            answer = data.get("response", "").strip()
            if not answer:
                return "No response generated. Please try again.", True
            return answer, True
    except httpx.TimeoutException:
        return (
            "Request timed out. The model may still be loading. Please try again.",
            True,
        )
    except Exception as exc:
        logger.warning("Ollama request failed: %s", exc)
        return (
            f"Failed to connect to Ollama: {exc}. "
            "Ensure Ollama is running on localhost:11434.",
            False,
        )
