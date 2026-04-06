"""
Telegram AI Bot — Main entry point.

Initializes all services, registers handlers, and starts the bot
using long polling. Gracefully shuts down on SIGINT/SIGTERM.
"""

import asyncio

from telegram.ext import (
    Application,
    CallbackQueryHandler,
    CommandHandler,
    MessageHandler,
    filters,
)

from bot.config import load_settings
from bot.handlers.commands import (
    clear_command,
    help_command,
    model_callback,
    model_command,
    start_command,
    stats_command,
)
from bot.handlers.messages import handle_message
from bot.services.ai_service import AIService
from bot.services.conversation import ConversationStore
from bot.utils.logger import get_logger, setup_logging
from bot.utils.rate_limiter import RateLimiter


logger = get_logger(__name__)


async def post_init(application: Application) -> None:
    """Called after the Application has been initialized."""
    logger.info("Bot initialized — setting commands menu")
    await application.bot.set_my_commands([
        ("start", "👋 Start the bot"),
        ("help", "📖 Show help"),
        ("model", "🤖 Switch AI model"),
        ("clear", "🗑️ Clear conversation"),
        ("stats", "📊 View your stats"),
    ])


async def error_handler(update: object, context) -> None:
    """Global error handler — logs errors without crashing."""
    logger.error("Unhandled exception: %s", context.error, exc_info=context.error)


def main() -> None:
    """Build and run the Telegram bot."""

    # ── Load config ──────────────────────────────────────────────────────
    settings = load_settings()
    setup_logging(settings.log_level)

    logger.info("=" * 60)
    logger.info("  🤖  Telegram AI Bot v1.0.0")
    logger.info("  📡  Starting up...")
    logger.info("=" * 60)

    # ── Initialize services ──────────────────────────────────────────────
    conversation_store = ConversationStore(
        max_messages=settings.max_history_messages,
        ttl_minutes=settings.history_ttl_minutes,
    )

    ai_service = AIService(
        api_key=settings.openrouter_api_key,
        default_model=settings.default_model,
        system_prompt=settings.system_prompt,
        max_tokens=settings.max_tokens,
        temperature=settings.temperature,
    )

    rate_limiter = RateLimiter(
        max_requests=settings.rate_limit_messages,
        window_seconds=settings.rate_limit_window_seconds,
    )

    # ── Build application ────────────────────────────────────────────────
    app = (
        Application.builder()
        .token(settings.telegram_token)
        .post_init(post_init)
        .build()
    )

    # Inject services into bot_data for handler access
    app.bot_data["settings"] = settings
    app.bot_data["conversation_store"] = conversation_store
    app.bot_data["ai_service"] = ai_service
    app.bot_data["rate_limiter"] = rate_limiter

    # ── Register handlers ────────────────────────────────────────────────
    app.add_handler(CommandHandler("start", start_command))
    app.add_handler(CommandHandler("help", help_command))
    app.add_handler(CommandHandler("model", model_command))
    app.add_handler(CommandHandler("clear", clear_command))
    app.add_handler(CommandHandler("stats", stats_command))

    # Inline keyboard callbacks
    app.add_handler(CallbackQueryHandler(model_callback))

    # Text messages (not commands)
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_message))

    # Global error handler
    app.add_error_handler(error_handler)

    # ── Start polling ────────────────────────────────────────────────────
    logger.info("✅ Bot is running! Press Ctrl+C to stop.")
    app.run_polling(
        allowed_updates=["message", "callback_query"],
        drop_pending_updates=True,
    )


if __name__ == "__main__":
    main()
