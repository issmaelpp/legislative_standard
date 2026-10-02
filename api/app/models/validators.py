from __future__ import annotations
import re

DATE_PATTERN = re.compile(
    r"^\d{4}-\d{2}-\d{2}(T\d{2}:\d{2}:\d{2}(\.\d+)?(Z|[+-]\d{2}:\d{2})?)?$"
)


def validate_optional_date(value: str | None) -> str | None:
    if value is not None and not DATE_PATTERN.match(value):
        raise ValueError(
            f"Invalid date format. Expected YYYY-MM-DD or ISO 8601, got: {value}"
        )
    return value
