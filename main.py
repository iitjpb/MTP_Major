"""
Main entry point for the AI Office Assistant.
Starts the Telegram bot backed by the LangGraph orchestrator.
"""
from __future__ import annotations
import asyncio
import logging
import os

from telegram.ext import ApplicationBuilder, CommandHandler, MessageHandler, filters

from config import settings
from graph.orchestrator import build_graph, get_checkpointer
from bot.handlers import (
    set_graph,
    start_command,
    help_command,
    status_command,
    message_handler,
)

logging.basicConfig(
    level=getattr(logging, settings.LOG_LEVEL, logging.INFO),
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
)
logger = logging.getLogger(__name__)


def main():
    logger.info("Starting AI Office Assistant...")

    # Ensure data directory exists
    os.makedirs("data", exist_ok=True)

    # ── Build LangGraph ───────────────────────────────────────────────────────
    checkpointer = get_checkpointer()
    graph = build_graph(checkpointer=checkpointer)
    set_graph(graph)
    logger.info("LangGraph compiled and ready.")

    # ── Build Telegram Application ────────────────────────────────────────────
    app = (
        ApplicationBuilder()
        .token(settings.TELEGRAM_BOT_TOKEN)
        .concurrent_updates(True)
        .build()
    )

    # Register handlers
    app.add_handler(CommandHandler("start", start_command))
    app.add_handler(CommandHandler("help", help_command))
    app.add_handler(CommandHandler("status", status_command))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, message_handler))

    logger.info("Telegram bot starting. Polling for updates...")
    app.run_polling(drop_pending_updates=True)


if __name__ == "__main__":
    main()
