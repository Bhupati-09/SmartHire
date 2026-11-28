
import re


def clean_text(text: str | None) -> str:
    """Normalize text for consistent matching."""
    if not isinstance(text, str):
        return ""

    return re.sub(r"\s+", " ", text.strip()).lower()
