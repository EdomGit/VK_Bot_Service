"""Двусторонняя сверка строк CRM ↔ Альткрафт."""

from __future__ import annotations

from typing import Sequence


STATUS_IN_ALT = "Есть в Альткрафте"
STATUS_NOT_IN_ALT = "Нет в Альткрафте"
STATUS_IN_CRM = "Есть в CRM"
STATUS_NOT_IN_CRM = "Нет в CRM"


def reconcile(crm_rows: Sequence[str], alt_rows: Sequence[str]) -> list[tuple[str, str, str, str]]:
    """
    Построчная сверка по полному совпадению строки через set (O(n+m)).

    Число строк результата = max(len(crm), len(alt)).
    Для недостающих ячеек — пустая строка; статус только напротив реальной строки.
    """
    crm_set = set(crm_rows)
    alt_set = set(alt_rows)

    max_len = max(len(crm_rows), len(alt_rows))
    result: list[tuple[str, str, str, str]] = []

    for i in range(max_len):
        if i < len(crm_rows):
            crm_value = crm_rows[i]
            crm_status = STATUS_IN_ALT if crm_value in alt_set else STATUS_NOT_IN_ALT
        else:
            crm_value = ""
            crm_status = ""

        if i < len(alt_rows):
            alt_value = alt_rows[i]
            alt_status = STATUS_IN_CRM if alt_value in crm_set else STATUS_NOT_IN_CRM
        else:
            alt_value = ""
            alt_status = ""

        result.append((crm_value, crm_status, alt_value, alt_status))

    return result
