"""Конфигурация бота: секреты только из окружения."""

from __future__ import annotations

import os
from pathlib import Path

from dotenv import load_dotenv

ROOT_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = ROOT_DIR / "data"

load_dotenv(ROOT_DIR / ".env")


def get_vk_token() -> str:
    token = os.getenv("VK_TOKEN", "").strip()
    if not token:
        raise RuntimeError(
            "Не задан VK_TOKEN. Скопируйте .env.example в .env и укажите токен сообщества."
        )
    return token
