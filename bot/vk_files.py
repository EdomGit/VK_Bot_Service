"""Скачивание CSV из вложений сообщений VK."""

from __future__ import annotations

import logging
from typing import Any

import aiohttp
from vkbottle.bot import Message

logger = logging.getLogger(__name__)


class VkFileError(Exception):
    """Ошибка работы с файлами VK."""


def extract_csv_attachment(message: Message) -> Any | None:
    """Ищет среди вложений документ с расширением .csv."""
    if not message.attachments:
        return None

    for attachment in message.attachments:
        doc = getattr(attachment, "doc", None)
        if doc is None:
            continue
        title = (getattr(doc, "title", None) or "").lower()
        ext = (getattr(doc, "ext", None) or "").lower()
        if ext == "csv" or title.endswith(".csv"):
            return doc
    return None


async def download_csv_from_message(message: Message) -> bytes:
    """Скачивает CSV-документ из сообщения. Бросает VkFileError при проблемах."""
    doc = extract_csv_attachment(message)
    if doc is None:
        raise VkFileError("Нужен файл с расширением .csv. Пришлите документ CSV.")

    url = getattr(doc, "url", None)
    if not url:
        raise VkFileError("Не удалось получить ссылку на файл.")

    try:
        async with aiohttp.ClientSession() as session:
            async with session.get(url) as resp:
                if resp.status != 200:
                    raise VkFileError(f"Не удалось скачать файл (HTTP {resp.status}).")
                data = await resp.read()
    except VkFileError:
        raise
    except Exception as exc:
        logger.exception("Ошибка скачивания CSV")
        raise VkFileError("Ошибка при скачивании файла.") from exc

    if not data:
        raise VkFileError("Скачанный файл пустой.")
    return data
