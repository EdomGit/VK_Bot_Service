"""Чтение CSV и запись Results.csv."""

from __future__ import annotations

import csv
from pathlib import Path
from typing import Iterable, Sequence

RESULT_HEADERS = (
    "Данные CRM",
    "Сверка с Альткрафтом",
    "Данные Альткрафта",
    "Сверка с CRM",
)

DELIMITER = ";"


class CsvReadError(Exception):
    """Не удалось прочитать или разобрать CSV."""


def _decode_bytes(raw: bytes) -> str:
    for encoding in ("utf-8-sig", "cp1251"):
        try:
            return raw.decode(encoding)
        except UnicodeDecodeError:
            continue
    raise CsvReadError("Не удалось определить кодировку файла (ожидаются utf-8 или cp1251).")


def parse_csv_bytes(raw: bytes) -> list[str]:
    """
    Читает CSV из байтов построчно.
    Нормализация: strip по краям; пустые строки игнорируются.
    Сравнение — полное совпадение всей строки (разделитель ; внутри строки сохраняется).
    """
    if not raw:
        raise CsvReadError("Файл пустой.")

    try:
        text = _decode_bytes(raw)
    except CsvReadError:
        raise

    rows: list[str] = []
    for line in text.splitlines():
        normalized = line.strip()
        if normalized:
            rows.append(normalized)

    if not rows:
        raise CsvReadError("Файл не содержит данных.")

    return rows


def write_results_csv(path: Path | str, rows: Iterable[Sequence[str]]) -> Path:
    """Пишет Results.csv в utf-8-sig с разделителем ;."""
    out = Path(path)
    try:
        with out.open("w", encoding="utf-8-sig", newline="") as fh:
            writer = csv.writer(fh, delimiter=DELIMITER, lineterminator="\n")
            writer.writerow(RESULT_HEADERS)
            for row in rows:
                writer.writerow(list(row))
    except OSError as exc:
        raise CsvReadError(f"Ошибка записи Results.csv: {exc}") from exc
    return out
