"""
Telegram message handler.

Processes incoming text messages, applies rate limiting,
manages conversation history, and returns AI responses
with a typing indicator for better UX.
"""

from telegram import Update
from telegram.constants import ChatAction, ParseMode
from telegram.ext import ContextTypes

from bot.config import Settings
from bot.services.ai_service import AIService
from bot.services.conversation import ConversationStore
from bot.utils.logger import get_logger
from bot.utils.rate_limiter import RateLimiter

logger = get_logger(__name__)

# Maximum message length for Telegram
_MAX_TELEGRAM_LENGTH = 4096


async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """
    Handle incoming text messages.

    Flow:
        1. Check rate limit
        2. Show typing indicator
        3. Build conversation context (history + new message)
        4. Send to AI service
        5. Store response in history
        6. Reply to user with formatted response
    """
    user = update.effective_user
    user_text = update.message.text
    settings: Settings = context.bot_data["settings"]
    store: ConversationStore = context.bot_data["conversation_store"]
    ai: AIService = context.bot_data["ai_service"]
    limiter: RateLimiter = context.bot_data["rate_limiter"]

    # ── 1. Rate limit check ──────────────────────────────────────────────
    result = limiter.check(user.id)
    if not result.allowed:
        await update.message.reply_text(
            f"⏳ Slow down\\! You've reached the limit of "
            f"*{result.limit}* messages per minute\\.\n\n"
            f"Try again in *{result.reset_in:.0f}s*\\.",
            parse_mode=ParseMode.MARKDOWN_V2,
        )
        return

    # ── 2. Typing indicator ──────────────────────────────────────────────
    await update.message.chat.send_action(ChatAction.TYPING)

    logger.info(
        "Message from %s (%d): %s",
        user.first_name,
        user.id,
        user_text[:80] + ("..." if len(user_text) > 80 else ""),
    )

    # ── 3. Build context ─────────────────────────────────────────────────
    store.add(user.id, "user", user_text)
    history = store.get(user.id)

    # Determine model (user preference or default)
    user_model = store.get_model(user.id) or settings.default_model

    # ── 4. Call AI ───────────────────────────────────────────────────────
    response = await ai.chat(messages=history, model=user_model)

    if not response.success:
        logger.error("AI error for user %d: %s", user.id, response.error)
        await update.message.reply_text(
            "⚠️ Sorry, I couldn't generate a response\\. "
            "Please try again in a moment\\.",
            parse_mode=ParseMode.MARKDOWN_V2,
        )
        # Remove the failed user message from history
        store.clear(user.id)
        return

    # ── 5. Store AI response ─────────────────────────────────────────────
    store.add(user.id, "assistant", response.content)

    # ── 6. Send response ─────────────────────────────────────────────────
    await _send_response(update, response.content)

    # Log remaining rate limit
    if result.remaining <= 3:
        logger.info(
            "User %d has %d requests remaining in window",
            user.id,
            result.remaining,
        )


async def _send_response(update: Update, text: str) -> None:
    """
    Send a response, splitting if it exceeds Telegram's limit.

    First attempts to send with Markdown formatting. Falls back
    to plain text if Markdown parsing fails.
    """
    # Split long messages
    chunks = _split_message(text)

    for chunk in chunks:
        try:
            await update.message.reply_text(
                chunk,
                parse_mode=ParseMode.MARKDOWN,
            )
        except Exception:
            # Fallback: send without Markdown if parsing fails
            try:
                await update.message.reply_text(chunk)
            except Exception as e:
                logger.error("Failed to send message: %s", e)


def _split_message(text: str, max_length: int = _MAX_TELEGRAM_LENGTH) -> list[str]:
    """
    Split a long message into chunks that fit Telegram's limit.

    Tries to split at paragraph boundaries, then sentence boundaries,
    then falls back to hard splitting.
    """
    if len(text) <= max_length:
        return [text]

    chunks: list[str] = []
    remaining = text

    while remaining:
        if len(remaining) <= max_length:
            chunks.append(remaining)
            break

        # Try to split at a paragraph boundary
        split_pos = remaining.rfind("\n\n", 0, max_length)

        # Try sentence boundary
        if split_pos == -1:
            split_pos = remaining.rfind(". ", 0, max_length)
            if split_pos != -1:
                split_pos += 1  # Include the period

        # Try newline
        if split_pos == -1:
            split_pos = remaining.rfind("\n", 0, max_length)

        # Hard split
        if split_pos == -1:
            split_pos = max_length

        chunks.append(remaining[:split_pos].strip())
        remaining = remaining[split_pos:].strip()

    return chunks
