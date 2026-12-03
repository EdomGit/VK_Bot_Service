"""Точка входа VK-бота сверки CSV."""

from __future__ import annotations

import logging
import sys

from vkbottle import Bot

from bot.config import DATA_DIR, get_vk_token
from bot.handlers import setup_handlers


def main() -> None:
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
        stream=sys.stdout,
    )

    DATA_DIR.mkdir(parents=True, exist_ok=True)

    token = get_vk_token()
    bot = Bot(token=token)
    setup_handlers(bot)
    logging.getLogger(__name__).info(
        "Бот запущен. Результаты будут сохраняться в %s", DATA_DIR
    )
    bot.run()


if __name__ == "__main__":
    main()
