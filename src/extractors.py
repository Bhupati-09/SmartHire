
import json
import re
from datetime import date
from pathlib import Path

from src.cleaning import clean_text


PROJECT_ROOT = Path(__file__).resolve().parent.parent


def extract_skills(text: str, vocab_path="skills/skills_vocab.json") -> list:
    """Extract known skills from resume or job-description text."""
    cleaned = clean_text(text)
    if not cleaned:
        return []

    vocab_file = Path(vocab_path)
    if not vocab_file.is_absolute():
        vocab_file = PROJECT_ROOT / vocab_file

    with vocab_file.open("r", encoding="utf-8") as file:
        vocabulary = json.load(file)

    detected = set()

    for skills in vocabulary.values():
        for skill in skills:
            skill_text = skill.lower()
            pattern = rf"(?<![A-Za-z0-9]){re.escape(skill_text)}(?![A-Za-z0-9])"

            if re.search(pattern, cleaned):
                detected.add(skill_text)

    return sorted(detected)


def extract_years(text: str) -> float | None:
    """Extract approximate years of experience; None means not mentioned."""
    cleaned = clean_text(text)

    if not cleaned:
        return None

    if re.search(r"\bno (?:work )?experience\b", cleaned):
        return 0.0

    experience_values = []

    year_pattern = r"\b(\d+(?:\.\d+)?)\s*\+?\s*(?:years?|yrs?)\b"
    for value in re.findall(year_pattern, cleaned):
        experience_values.append(float(value))

    month_pattern = r"\b(\d+(?:\.\d+)?)\s*-?\s*(?:months?|mos?)\b"
    for value in re.findall(month_pattern, cleaned):
        experience_values.append(float(value) / 12)

    date_pattern = (
        r"\b((?:19|20)\d{2})\s*"
        r"(?:-|–|—|to)\s*"
        r"((?:19|20)\d{2}|present|current|now)\b"
    )

    current_year = date.today().year

    for start, end in re.findall(date_pattern, cleaned):
        start_year = int(start)
        end_year = current_year if end in ("present", "current", "now") else int(end)

        if end_year >= start_year:
            experience_values.append(float(end_year - start_year))

    if not experience_values:
        return None

    return round(max(experience_values), 2)


def extract_degree(text: str) -> int | None:
    """
    Extract the highest education level mentioned.

    1 = Diploma
    2 = Bachelor's
    3 = Master's
    4 = PhD
    None = Education not mentioned
    """
    cleaned = clean_text(text)

    if not cleaned:
        return None

    degree_patterns = {
        4: [
            r"\bph\.?\s*d\.?\b",
            r"\bdoctorate\b",
            r"\bdoctoral degree\b",
        ],
        3: [
            r"\bmaster'?s degree\b",
            r"\bmasters\b",
            r"\bm\.?tech\b",
            r"\bm\.?sc\b",
            r"\bmba\b",
            r"\bmca\b",
        ],
        2: [
            r"\bbachelor'?s degree\b",
            r"\bbachelors\b",
            r"\bb\.?tech\b",
            r"\bb\.?e\.?\b",
            r"\bb\.?sc\b",
            r"\bb\.?a\.?\b",
        ],
        1: [
            r"\bdiploma\b",
            r"\bpolytechnic\b",
        ],
    }

    for level in [4, 3, 2, 1]:
        for pattern in degree_patterns[level]:
            if re.search(pattern, cleaned):
                return level

    return None
