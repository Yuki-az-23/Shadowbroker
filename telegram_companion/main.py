import logging
import sys

from config import get_settings

logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(name)s] %(levelname)s: %(message)s")
logger = logging.getLogger(__name__)


def main() -> None:
    settings = get_settings()
    if not settings.telegram_bot_token:
        logger.error("COMPANION_TELEGRAM_BOT_TOKEN is required")
        sys.exit(1)
    from bot import create_app
    app = create_app()
    logger.info("Starting Shadowbroker Companion bot (model=%s)", settings.ollama_model)
    app.run_polling(drop_pending_updates=True)


if __name__ == "__main__":
    main()