import re

from src.cleaning import clean_text
from src.extractors import extract_skills, extract_years, extract_degree



def extract_requirements(text: str) -> list:
    """Extract structured requirements from a job description."""

    if not isinstance(text, str) or not text.strip():
        return []

    import re

    sentences = re.split(r"[.!?\n;]+", text)

    requirements = []

    mandatory_words = [
        "must have",
        "required",
        "essential",
        "minimum",
        "at least",
        "mandatory",
    ]

    preferred_words = [
        "preferred",
        "nice to have",
        "plus",
        "bonus",
        "desirable",
        "ideally",
        "advantage",
        "useful",
        "beneficial",
    ]

    not_required_patterns = [
        r"\bnot required\b",
        r"\bnot mandatory\b",
        r"\bno requirement for\b",
        r"\bnot necessary\b",
        r"\boptional\b",
    ]

    for sentence in sentences:

        cleaned = clean_text(sentence)

        if not cleaned:
            continue

        # Check negative requirements first.
        if any(
            re.search(pattern, cleaned)
            for pattern in not_required_patterns
        ):
            importance = "optional"

        elif any(word in cleaned for word in preferred_words):
            importance = "preferred"

        elif any(word in cleaned for word in mandatory_words):
            importance = "mandatory"

        else:
            importance = "mandatory"

        skills = extract_skills(cleaned)

        for skill in skills:
            requirements.append({
                "requirement": skill,
                "type": "skill",
                "importance": importance,
            })

        years = extract_years(cleaned)

        if years is not None:
            requirements.append({
                "requirement": years,
                "type": "experience",
                "importance": importance,
            })

        degree = extract_degree(cleaned)

        if degree is not None:
            requirements.append({
                "requirement": degree,
                "type": "degree",
                "importance": importance,
            })

    return requirements
