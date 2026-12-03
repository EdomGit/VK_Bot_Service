"""Хендлеры сценария сверки двух CSV."""

from __future__ import annotations

import logging

from vkbottle import Bot
from vkbottle.bot import BotLabeler, Message

from bot.config import DATA_DIR
from bot.csv_utils import CsvReadError, parse_csv_bytes, write_results_csv
from bot.reconcile import reconcile
from bot.states import DialogState, store
from bot.vk_files import (
    VkFileError,
    download_csv_from_message,
    extract_csv_attachment,
)

logger = logging.getLogger(__name__)

labeler = BotLabeler()

START_COMMANDS = {"/start", "начать", "старт"}

MSG_ASK_FIRST = "Пришлите первый CSV-файл"
MSG_ASK_SECOND = "Первый файл принят. Теперь пришлите второй CSV-файл "
MSG_PROCESSING = "Сверяю файлы, подождите…"
MSG_SAVED = "Файл успешно сохранен в выделенную папку"
MSG_UNEXPECTED = (
    "Произошла ошибка. Сценарий остановлен — начните заново, прислав первый CSV."
)


def _reset_with_error(user_id: int, text: str) -> str:
    store.reset(user_id)
    return (
        f"{text}\n\nСценарий остановлен. Чтобы начать снова, пришлите первый CSV."
    )


def _has_any_attachment(message: Message) -> bool:
    return bool(message.attachments)


@labeler.message()
async def dialog_handler(message: Message) -> None:
    user_id = message.from_id
    text = (message.text or "").strip().lower()

    if text in START_COMMANDS:
        store.reset(user_id)
        await message.answer(MSG_ASK_FIRST)
        return

    session = store.get(user_id)

    try:
        has_csv = extract_csv_attachment(message) is not None
        has_attachment = _has_any_attachment(message)

        if session.state == DialogState.IDLE:
            if has_attachment and not has_csv:
                raise VkFileError(
                    "Нужен файл с расширением .csv. Пришлите документ CSV."
                )
            if not has_csv:
                await message.answer(MSG_ASK_FIRST)
                return
            await _handle_first_csv(message)
            return

        if session.state == DialogState.WAITING_ALT:
            if has_attachment and not has_csv:
                raise VkFileError(
                    "Нужен файл с расширением .csv. Пришлите документ CSV."
                )
            if not has_csv:
                await message.answer(
                    "Жду второй CSV-файл. "
                    "Пришлите документ с расширением .csv."
                )
                return
            await _handle_second_csv(message)
            return

        if session.state == DialogState.PROCESSING:
            await message.answer("Идёт обработка предыдущих файлов, подождите…")
            return

    except (CsvReadError, VkFileError) as exc:
        logger.warning("Ошибка сценария для user_id=%s: %s", user_id, exc)
        await message.answer(_reset_with_error(user_id, str(exc)))
    except Exception:
        logger.exception("Неожиданная ошибка для user_id=%s", user_id)
        await message.answer(_reset_with_error(user_id, MSG_UNEXPECTED))


async def _handle_first_csv(message: Message) -> None:
    user_id = message.from_id
    raw = await download_csv_from_message(message)
    rows = parse_csv_bytes(raw)
    store.set_state(user_id, DialogState.WAITING_ALT, crm_rows=rows)
    await message.answer(MSG_ASK_SECOND)


async def _handle_second_csv(message: Message) -> None:
    user_id = message.from_id
    session = store.get(user_id)
    crm_rows = list(session.crm_rows)

    store.set_state(user_id, DialogState.PROCESSING)
    await message.answer(MSG_PROCESSING)

    raw = await download_csv_from_message(message)
    alt_rows = parse_csv_bytes(raw)
    result_rows = reconcile(crm_rows, alt_rows)

    try:
        DATA_DIR.mkdir(parents=True, exist_ok=True)
        result_path = DATA_DIR / "Results.csv"
        write_results_csv(result_path, result_rows)
    except CsvReadError:
        raise
    except OSError as exc:
        logger.exception("Ошибка сохранения Results.csv")
        raise CsvReadError(f"Ошибка записи Results.csv: {exc}") from exc

    await message.answer(MSG_SAVED)
    store.reset(user_id)


def setup_handlers(bot: Bot) -> None:
    bot.labeler.load(labeler)
