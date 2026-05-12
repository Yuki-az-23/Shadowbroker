import json
import logging

from telegram import Update
from telegram.ext import Application, CommandHandler, MessageHandler, filters, ContextTypes

from config import get_settings
from conversation import get_history, add_message, clear as clear_history
from models import ChatMessage, ToolCall
from ollama_client import chat, list_models, is_available as ollama_ok
from shadowbroker_client import is_available as sb_ok, feed_health as sb_feed_health, ai_intel_status as sb_ai_status
from tool_registry import TOOLS
from tool_executor import execute
from prompts import SYSTEM_PROMPT, TOOL_RESULT_PROMPT

logger = logging.getLogger(__name__)
_settings = get_settings()
_MAX_TOOL_ROUNDS = 5


async def cmd_start(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    ollama = "online" if await ollama_ok() else "offline"
    sb = "online" if await sb_ok() else "offline"
    await update.message.reply_text(
        f"Shadowbroker Companion\n\n"
        f"Ollama: {ollama}\n"
        f"Shadowbroker: {sb}\n"
        f"Model: {_settings.ollama_model}\n\n"
        f"Commands:\n"
        f"/status — check service health\n"
        f"/resources — probe available data sources\n"
        f"/setup — setup checklist\n"
        f"/models — list available Ollama models\n"
        f"/clear — clear conversation history\n"
        f"/model <name> — switch model\n\n"
        f"Ask me anything about global intelligence, regions, IPs, or threats."
    )


async def cmd_status(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    ollama = "online" if await ollama_ok() else "offline"
    sb = "online" if await sb_ok() else "offline"
    await update.message.reply_text(f"Ollama: {ollama}\nShadowbroker: {sb}")


async def cmd_models(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    try:
        models = await list_models()
        await update.message.reply_text("Available models:\n" + "\n".join(f"  {m}" for m in models))
    except Exception as exc:
        await update.message.reply_text(f"Failed to list models: {exc}")


async def cmd_clear(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    clear_history(update.effective_chat.id)
    await update.message.reply_text("Conversation history cleared.")


async def cmd_model(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    if not context.args:
        await update.message.reply_text(f"Current model: {_settings.ollama_model}")
        return
    _settings.ollama_model = context.args[0]
    await update.message.reply_text(f"Switched to model: {_settings.ollama_model}")


async def cmd_resources(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Probe Shadowbroker for available data sources and report status."""
    lines = ["Shadowbroker Data Resources\n"]
    try:
        feeds = await sb_feed_health()
        sources = feeds if isinstance(feeds, list) else feeds.get("feeds", feeds.get("sources", []))
        if isinstance(sources, list):
            for s in sources:
                name = s.get("name", s.get("feed", "unknown"))
                status = s.get("status", s.get("healthy", "unknown"))
                emoji = "+" if str(status).lower() in ("ok", "true", "healthy", "alive", "1") else "-"
                lines.append(f"  {emoji} {name}: {status}")
        else:
            lines.append(f"  Feed data: {feeds}")
    except Exception as exc:
        lines.append(f"  Feeds: unavailable ({exc})")

    try:
        ai = await sb_ai_status()
        pin_count = ai.get("pin_count", "?")
        caps = ai.get("capabilities", [])
        lines.append(f"\nAI Intel pins: {pin_count}")
        if caps:
            lines.append(f"AI capabilities: {', '.join(caps)}")
    except Exception as exc:
        lines.append(f"\nAI Intel: unavailable ({exc})")

    ollama_status = "online" if await ollama_ok() else "offline"
    lines.append(f"\nOllama: {ollama_status} (model: {_settings.ollama_model})")
    api_key_set = "yes" if _settings.ollama_api_key else "no"
    lines.append(f"Ollama API key: {api_key_set}")
    admin_set = "yes" if _settings.admin_key else "no"
    lines.append(f"Admin key: {admin_set} (needed for Shodan/UW)")

    await update.message.reply_text("\n".join(lines))


async def cmd_setup(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Show setup questions to configure the companion."""
    await update.message.reply_text(
        "Setup Checklist\n\n"
        "1. Is Ollama running? (COMPANION_OLLAMA_BASE_URL)\n"
        "   Default: http://localhost:11434\n\n"
        "2. Do you have an Ollama API key for cloud models?\n"
        "   Set: COMPANION_OLLAMA_API_KEY\n"
        "   Required for: kimi-k2.6:cloud and other cloud models\n\n"
        "3. Which model to use?\n"
        "   Default: kimi-k2.6:cloud\n"
        "   Change with: /model <name>\n\n"
        "4. Is the Shadowbroker backend running?\n"
        "   Set: COMPANION_SHADOWBROKER_URL\n"
        "   Default: http://localhost:8000\n\n"
        "5. Do you have an Admin Key for restricted endpoints?\n"
        "   Set: COMPANION_ADMIN_KEY\n"
        "   Needed for: Shodan, Unusual Whales\n\n"
        "6. Do you have a Telegram bot token?\n"
        "   Set: COMPANION_TELEGRAM_BOT_TOKEN\n"
        "   Get one from: @BotFather\n\n"
        "Use /resources to check what data sources are live."
    )


async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    chat_id = update.effective_chat.id
    user_text = update.message.text

    add_message(chat_id, ChatMessage(role="user", content=user_text))
    messages = [ChatMessage(role="system", content=SYSTEM_PROMPT)] + get_history(chat_id)

    for _ in range(_MAX_TOOL_ROUNDS):
        response = await chat(messages, tools=TOOLS)

        if response.tool_calls:
            add_message(chat_id, ChatMessage(role="assistant", content=response.content))
            for tc in response.tool_calls:
                result_text = await execute(tc)
                tool_msg = TOOL_RESULT_PROMPT.format(tool_name=tc.name, result=result_text)
                add_message(chat_id, ChatMessage(role="tool", content=tool_msg))
                messages = [ChatMessage(role="system", content=SYSTEM_PROMPT)] + get_history(chat_id)
            continue

        add_message(chat_id, ChatMessage(role="assistant", content=response.content))

        chunks = [response.content[i:i+4096] for i in range(0, len(response.content), 4096)]
        for chunk in chunks:
            await update.message.reply_text(chunk)
        return

    await update.message.reply_text("(Reached max tool rounds — some tools may not have completed)")


def create_app() -> Application:
    app = Application.builder().token(_settings.telegram_bot_token).build()
    app.add_handler(CommandHandler("start", cmd_start))
    app.add_handler(CommandHandler("status", cmd_status))
    app.add_handler(CommandHandler("models", cmd_models))
    app.add_handler(CommandHandler("clear", cmd_clear))
    app.add_handler(CommandHandler("model", cmd_model))
    app.add_handler(CommandHandler("resources", cmd_resources))
    app.add_handler(CommandHandler("setup", cmd_setup))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_message))
    return app