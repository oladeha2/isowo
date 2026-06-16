"""Generic HTTP client for the OpenRouter chat completions API."""

import httpx

from src.core.exceptions import LLMServiceError
from src.core.logging import logger
from src.core.settings import settings

_DEFAULT_MODEL = "anthropic/claude-sonnet-4"


class OpenRouterService:
    """Thin async wrapper around OpenRouter's chat completions endpoint."""

    @staticmethod
    async def chat(
        messages: list[dict[str, str]],
        model: str = _DEFAULT_MODEL,
    ) -> str:
        """Send a chat completion request and return the content string."""
        url = f"{settings.OPENROUTER_BASE_URL}/chat/completions"
        headers = {
            "Authorization": f"Bearer {settings.OPENROUTER_API_KEY}",
            "Content-Type": "application/json",
        }
        payload = {"model": model, "messages": messages}

        try:
            async with httpx.AsyncClient() as client:
                response = await client.post(url, json=payload, headers=headers, timeout=60)
                response.raise_for_status()

            data = response.json()
            return data["choices"][0]["message"]["content"]
        except httpx.HTTPStatusError as exc:
            logger.error(
                "OpenRouter returned {status}: {body}",
                status=exc.response.status_code,
                body=exc.response.text[:500],
            )
            raise LLMServiceError from exc
        except (httpx.TimeoutException, KeyError, IndexError) as exc:
            logger.error("OpenRouter request failed: {err}", err=str(exc))
            raise LLMServiceError from exc
