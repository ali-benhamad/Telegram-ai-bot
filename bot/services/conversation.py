"""
Conversation history manager.

Maintains per-user message history with automatic expiration and
configurable context window. Provides the message list in the
OpenAI-compatible format expected by OpenRouter.

Usage:
    store = ConversationStore(max_messages=20, ttl_minutes=60)
    store.add(user_id, "user", "Hello!")
    store.add(user_id, "assistant", "Hi there!")
    history = store.get(user_id)
"""

import time
from dataclasses import dataclass, field

from bot.utils.logger import get_logger

logger = get_logger(__name__)


@dataclass
class Message:
    """A single conversation message."""
    role: str        # "user", "assistant", or "system"
    content: str
    timestamp: float = field(default_factory=time.time)


@dataclass
class _Conversation:
    """All messages for a single user."""
    messages: list[Message] = field(default_factory=list)
    last_active: float = field(default_factory=time.time)
    model_id: str = ""   # User's selected model


class ConversationStore:
    """
    In-memory conversation history with TTL and size limits.

    Args:
        max_messages: Maximum messages to retain per user.
        ttl_minutes: Minutes of inactivity before auto-clearing history.
    """

    def __init__(self, max_messages: int = 20, ttl_minutes: int = 60) -> None:
        self.max_messages = max_messages
        self.ttl_seconds = ttl_minutes * 60
        self._store: dict[int, _Conversation] = {}

    def _get_or_create(self, user_id: int) -> _Conversation:
        """Get existing conversation or create a new one."""
        if user_id not in self._store:
            self._store[user_id] = _Conversation()
        conv = self._store[user_id]

        # Check TTL — auto-clear stale conversations
        if time.time() - conv.last_active > self.ttl_seconds:
            logger.info("Conversation expired for user %d (TTL: %dm)", user_id, self.ttl_seconds // 60)
            conv.messages.clear()

        conv.last_active = time.time()
        return conv

    def add(self, user_id: int, role: str, content: str) -> None:
        """
        Add a message to a user's conversation history.

        Args:
            user_id: Telegram user ID.
            role: Message role ("user" or "assistant").
            content: Message text content.
        """
        conv = self._get_or_create(user_id)
        conv.messages.append(Message(role=role, content=content))

        # Trim to max size (keep most recent)
        if len(conv.messages) > self.max_messages:
            trimmed = len(conv.messages) - self.max_messages
            conv.messages = conv.messages[-self.max_messages:]
            logger.debug("Trimmed %d old messages for user %d", trimmed, user_id)

    def get(self, user_id: int) -> list[dict[str, str]]:
        """
        Get conversation history in OpenAI-compatible format.

        Args:
            user_id: Telegram user ID.

        Returns:
            List of {"role": ..., "content": ...} dictionaries.
        """
        conv = self._get_or_create(user_id)
        return [{"role": m.role, "content": m.content} for m in conv.messages]

    def clear(self, user_id: int) -> int:
        """
        Clear a user's conversation history.

        Args:
            user_id: Telegram user ID.

        Returns:
            Number of messages that were cleared.
        """
        if user_id in self._store:
            count = len(self._store[user_id].messages)
            self._store[user_id].messages.clear()
            logger.info("Cleared %d messages for user %d", count, user_id)
            return count
        return 0

    def get_model(self, user_id: int) -> str:
        """Get the user's currently selected model ID."""
        return self._get_or_create(user_id).model_id

    def set_model(self, user_id: int, model_id: str) -> None:
        """Set the user's preferred model."""
        self._get_or_create(user_id).model_id = model_id
        logger.info("User %d switched model to %s", user_id, model_id)

    def get_stats(self, user_id: int) -> dict:
        """
        Get usage statistics for a user.

        Returns:
            Dict with message_count, model, and active duration.
        """
        conv = self._get_or_create(user_id)
        return {
            "message_count": len(conv.messages),
            "model": conv.model_id,
            "max_messages": self.max_messages,
        }
