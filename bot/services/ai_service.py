"""
Async AI service using OpenRouter API.

Handles communication with OpenRouter's Chat Completions endpoint
with retry logic, timeout handling, and structured error responses.
Supports multiple AI models and conversation context.

Usage:
    service = AIService(api_key="sk-...", model="mistralai/mixtral-8x7b-instruct")
    response = await service.chat(messages=[...])
"""

import asyncio
from dataclasses import dataclass

import httpx

from bot.utils.logger import get_logger

logger = get_logger(__name__)

_OPENROUTER_URL = "https://openrouter.ai/api/v1/chat/completions"
_MAX_RETRIES = 3
_RETRY_BACKOFF = [1.0, 2.0, 4.0]  # seconds
_TIMEOUT = 60.0  # seconds


@dataclass
class AIResponse:
    """Structured response from the AI service."""
    success: bool
    content: str
    model: str
    tokens_used: int = 0
    error: str = ""


class AIService:
    """
    Async client for OpenRouter Chat Completions API.

    Args:
        api_key: OpenRouter API key.
        default_model: Default model identifier.
        system_prompt: System message prepended to every conversation.
        max_tokens: Maximum tokens in the AI response.
        temperature: Sampling temperature (0.0–2.0).
    """

    def __init__(
        self,
        api_key: str,
        default_model: str,
        system_prompt: str,
        max_tokens: int = 1024,
        temperature: float = 0.7,
    ) -> None:
        self.api_key = api_key
        self.default_model = default_model
        self.system_prompt = system_prompt
        self.max_tokens = max_tokens
        self.temperature = temperature
        self._client = httpx.AsyncClient(timeout=_TIMEOUT)

    async def close(self) -> None:
        """Close the underlying HTTP client."""
        await self._client.aclose()

    async def chat(
        self,
        messages: list[dict[str, str]],
        model: str | None = None,
    ) -> AIResponse:
        """
        Send a conversation to the AI and get a response.

        Args:
            messages: Conversation history in OpenAI format.
            model: Override the default model for this request.

        Returns:
            AIResponse with the generated text or error details.
        """
        target_model = model or self.default_model

        # Prepend system prompt
        full_messages = [
            {"role": "system", "content": self.system_prompt},
            *messages,
        ]

        payload = {
            "model": target_model,
            "messages": full_messages,
            "max_tokens": self.max_tokens,
            "temperature": self.temperature,
        }

        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json",
            "HTTP-Referer": "https://github.com/telegram-ai-bot",
            "X-Title": "Telegram AI Bot",
        }

        last_error = ""

        for attempt in range(_MAX_RETRIES):
            try:
                logger.debug(
                    "AI request attempt %d/%d — model=%s, messages=%d",
                    attempt + 1,
                    _MAX_RETRIES,
                    target_model,
                    len(full_messages),
                )

                response = await self._client.post(
                    _OPENROUTER_URL,
                    json=payload,
                    headers=headers,
                )

                if response.status_code == 429:
                    wait = _RETRY_BACKOFF[attempt] if attempt < len(_RETRY_BACKOFF) else 4.0
                    logger.warning("Rate limited by OpenRouter, retrying in %.1fs", wait)
                    await asyncio.sleep(wait)
                    continue

                response.raise_for_status()
                data = response.json()

                content = data["choices"][0]["message"]["content"]
                tokens = data.get("usage", {}).get("total_tokens", 0)

                logger.info(
                    "AI response received — model=%s, tokens=%d, length=%d",
                    target_model,
                    tokens,
                    len(content),
                )

                return AIResponse(
                    success=True,
                    content=content.strip(),
                    model=target_model,
                    tokens_used=tokens,
                )

            except httpx.TimeoutException:
                last_error = "Request timed out"
                logger.warning("AI request timed out (attempt %d/%d)", attempt + 1, _MAX_RETRIES)

            except httpx.HTTPStatusError as e:
                last_error = f"HTTP {e.response.status_code}"
                logger.error("AI HTTP error: %s", last_error)

            except (KeyError, IndexError) as e:
                last_error = f"Unexpected response format: {e}"
                logger.error("AI response parsing error: %s", last_error)
                break  # Don't retry on parsing errors

            except Exception as e:
                last_error = str(e)
                logger.error("Unexpected AI error: %s", last_error)

            # Wait before retrying
            if attempt < _MAX_RETRIES - 1:
                wait = _RETRY_BACKOFF[attempt] if attempt < len(_RETRY_BACKOFF) else 4.0
                await asyncio.sleep(wait)

        return AIResponse(
            success=False,
            content="",
            model=target_model,
            error=last_error,
        )
