from __future__ import annotations
from datetime import date, datetime
import re

PARTIAL_DATE = re.compile(r'^\d{4}(?:-\d{2}){0,2}$')
DATE_TIME = re.compile(r'^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}(?:\.\d+)?(?:Z|[+-]\d{2}:\d{2})?$')


def validate_optional_date(value: str | None, *, allow_time: bool = True) -> str | None:
    if value is None:
        return None
    try:
        if PARTIAL_DATE.fullmatch(value):
            parts = list(map(int, value.split('-')))
            date(*(parts + [1] * (3 - len(parts))))
        elif allow_time and DATE_TIME.fullmatch(value):
            datetime.fromisoformat(value.replace('Z', '+00:00'))
        else:
            raise ValueError('Formato no compatible')
    except (ValueError, TypeError):
        raise ValueError(f'Invalid date format or calendar date: {value}. Expected YYYY, YYYY-MM, YYYY-MM-DD' + (' or ISO 8601 datetime' if allow_time else '')) from None
    return value
