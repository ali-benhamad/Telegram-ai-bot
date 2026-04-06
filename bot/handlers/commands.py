"""
Telegram command handlers.

Handles /start, /help, /model, /clear, and /stats commands
with inline keyboards and rich Markdown formatting.
"""

from telegram import InlineKeyboardButton, InlineKeyboardMarkup, Update
from telegram.constants import ParseMode
from telegram.ext import ContextTypes

from bot.config import AVAILABLE_MODELS, get_model_by_id
from bot.services.conversation import ConversationStore
from bot.utils.logger import get_logger

logger = get_logger(__name__)


# ── /start ───────────────────────────────────────────────────────────────────

async def start_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Welcome message with quick-action buttons."""
    user = update.effective_user
    logger.info("User %s (%d) started the bot", user.first_name, user.id)

    welcome = (
        f"👋 *Hey {user.first_name}\\!*\n\n"
        "I'm your personal AI assistant powered by state\\-of\\-the\\-art "
        "language models\\.\n\n"
        "💬 Just type any message and I'll respond\\!\n\n"
        "⚡ *Quick tips:*\n"
        "• I remember our conversation context\n"
        "• Switch AI models with /model\n"
        "• Clear history with /clear\n"
        "• View your stats with /stats"
    )

    keyboard = [
        [
            InlineKeyboardButton("🤖 Choose Model", callback_data="show_models"),
            InlineKeyboardButton("❓ Help", callback_data="show_help"),
        ]
    ]

    await update.message.reply_text(
        welcome,
        parse_mode=ParseMode.MARKDOWN_V2,
        reply_markup=InlineKeyboardMarkup(keyboard),
    )


# ── /help ────────────────────────────────────────────────────────────────────

HELP_TEXT = (
    "📖 *Available Commands*\n\n"
    "  /start — Welcome message\n"
    "  /help — Show this help\n"
    "  /model — Switch AI model\n"
    "  /clear — Clear conversation history\n"
    "  /stats — View your usage stats\n\n"
    "💡 *How it works:*\n"
    "Send me any text message and I'll respond using AI\\. "
    "I keep track of our conversation so I can understand context "
    "from previous messages\\.\n\n"
    "🔒 *Privacy:*\n"
    "Your conversation history is stored in memory only and "
    "automatically expires after 60 minutes of inactivity\\."
)


async def help_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Display help text with all available commands."""
    await update.message.reply_text(HELP_TEXT, parse_mode=ParseMode.MARKDOWN_V2)


# ── /model ───────────────────────────────────────────────────────────────────

async def model_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Show model selection inline keyboard."""
    store: ConversationStore = context.bot_data["conversation_store"]
    current_model = store.get_model(update.effective_user.id)

    buttons = []
    for model in AVAILABLE_MODELS:
        check = " ✅" if model.id == current_model else ""
        buttons.append([
            InlineKeyboardButton(
                f"{model.emoji} {model.name}{check}",
                callback_data=f"model:{model.id}",
            )
        ])

    text = (
        "🤖 *Select AI Model*\n\n"
        + "\n".join(
            f"{m.emoji} *{_escape_md(m.name)}* — _{_escape_md(m.description)}_"
            for m in AVAILABLE_MODELS
        )
    )

    await update.message.reply_text(
        text,
        parse_mode=ParseMode.MARKDOWN_V2,
        reply_markup=InlineKeyboardMarkup(buttons),
    )


async def model_callback(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Handle model selection from inline keyboard."""
    query = update.callback_query
    await query.answer()

    if query.data == "show_models":
        # Re-display model selection
        store: ConversationStore = context.bot_data["conversation_store"]
        current_model = store.get_model(query.from_user.id)

        buttons = []
        for model in AVAILABLE_MODELS:
            check = " ✅" if model.id == current_model else ""
            buttons.append([
                InlineKeyboardButton(
                    f"{model.emoji} {model.name}{check}",
                    callback_data=f"model:{model.id}",
                )
            ])

        text = (
            "🤖 *Select AI Model*\n\n"
            + "\n".join(
                f"{m.emoji} *{_escape_md(m.name)}* — _{_escape_md(m.description)}_"
                for m in AVAILABLE_MODELS
            )
        )

        await query.edit_message_text(
            text,
            parse_mode=ParseMode.MARKDOWN_V2,
            reply_markup=InlineKeyboardMarkup(buttons),
        )
        return

    if query.data == "show_help":
        await query.edit_message_text(HELP_TEXT, parse_mode=ParseMode.MARKDOWN_V2)
        return

    if query.data.startswith("model:"):
        model_id = query.data.removeprefix("model:")
        model = get_model_by_id(model_id)
        if not model:
            await query.edit_message_text("❌ Model not found.")
            return

        store: ConversationStore = context.bot_data["conversation_store"]
        store.set_model(query.from_user.id, model_id)
        logger.info("User %d selected model: %s", query.from_user.id, model.name)

        await query.edit_message_text(
            f"✅ Switched to *{_escape_md(model.name)}* {model.emoji}\n\n"
            f"_{_escape_md(model.description)}_",
            parse_mode=ParseMode.MARKDOWN_V2,
        )


# ── /clear ───────────────────────────────────────────────────────────────────

async def clear_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Clear the user's conversation history."""
    store: ConversationStore = context.bot_data["conversation_store"]
    count = store.clear(update.effective_user.id)
    logger.info("User %d cleared %d messages", update.effective_user.id, count)

    if count > 0:
        await update.message.reply_text(
            f"🗑️ Cleared *{count}* messages\\. Fresh start\\!",
            parse_mode=ParseMode.MARKDOWN_V2,
        )
    else:
        await update.message.reply_text("📭 History was already empty\\!")


# ── /stats ───────────────────────────────────────────────────────────────────

async def stats_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Show user's usage statistics."""
    store: ConversationStore = context.bot_data["conversation_store"]
    stats = store.get_stats(update.effective_user.id)

    model = get_model_by_id(stats["model"])
    model_name = f"{model.emoji} {model.name}" if model else "Default"

    text = (
        "📊 *Your Stats*\n\n"
        f"💬 Messages in history: *{stats['message_count']}* / {stats['max_messages']}\n"
        f"🤖 Current model: *{_escape_md(model_name)}*\n"
    )

    await update.message.reply_text(text, parse_mode=ParseMode.MARKDOWN_V2)


# ── Helpers ──────────────────────────────────────────────────────────────────

def _escape_md(text: str) -> str:
    """Escape special characters for Telegram MarkdownV2."""
    special = r"_*[]()~`>#+-=|{}.!"
    return "".join(f"\\{c}" if c in special else c for c in text)
