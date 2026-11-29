
import re

from src.extractors import (
    extract_skills,
    extract_years,
    extract_degree,
)


def is_negated_skill(text: str, skill: str) -> bool:
    """Check whether a skill is mentioned in a negative context."""
    cleaned = text.lower()
    escaped_skill = re.escape(skill.lower())
    negative_patterns = [
        rf"\bno experience with\s+{escaped_skill}\b",
        rf"\bno experience in\s+{escaped_skill}\b",
        rf"\bnever worked with\s+{escaped_skill}\b",
        rf"\bnever used\s+{escaped_skill}\b",
        rf"\bnot familiar with\s+{escaped_skill}\b",
        rf"\black experience in\s+{escaped_skill}\b",
        rf"\black experience with\s+{escaped_skill}\b",
        rf"\bno knowledge of\s+{escaped_skill}\b",
    ]
    if any(re.search(pattern, cleaned) for pattern in negative_patterns):
        return True

    for sentence in re.split(r"[.!?\n]+", cleaned):
        pronoun_negation = re.search(r"\bnever used them\b", sentence)
        if pronoun_negation and re.search(
            rf"(?<![A-Za-z0-9]){escaped_skill}(?![A-Za-z0-9])",
            sentence[:pronoun_negation.start()],
        ):
            return True

    return False


def has_practical_evidence(text: str, skill: str) -> bool:
    """Check whether the resume describes practical use of a skill."""
    cleaned = text.lower()
    escaped_skill = re.escape(skill.lower())
    evidence_patterns = [
        rf"\bused\s+{escaped_skill}\b",
        rf"\busing\s+{escaped_skill}\b",
        rf"\bexperience with\s+{escaped_skill}\b",
        rf"\bexperience in\s+{escaped_skill}\b",
        rf"\bworked with\s+{escaped_skill}\b",
        rf"\bdeveloped with\s+{escaped_skill}\b",
        rf"\bbuilt .*?\bwith\s+{escaped_skill}\b",
        rf"\b{escaped_skill}\s+(developer|engineer|specialist)\b",
        rf"\bproficient in\s+{escaped_skill}\b",
        rf"\bskilled in\s+{escaped_skill}\b",
        rf"\bexpertise in\s+{escaped_skill}\b",
    ]
    return any(re.search(pattern, cleaned) for pattern in evidence_patterns)


def match_requirements(resume_text: str, requirements: list) -> list:
    """
    Compare resume information against extracted JD requirements.
    """

    resume_skills = set(extract_skills(resume_text))
    resume_years = extract_years(resume_text)
    resume_degree = extract_degree(resume_text)

    results = []

    for item in requirements:

        requirement = item["requirement"]
        requirement_type = item["type"]
        importance = item["importance"]

        status = "Not mentioned"

        if requirement_type == "skill":

            if requirement in resume_skills:
                if is_negated_skill(resume_text, requirement):
                    status = "Not mentioned"
                elif has_practical_evidence(resume_text, requirement):
                    status = "Met"
                else:
                    status = "Mentioned"

        elif requirement_type == "experience":

            if resume_years is not None:

                if resume_years >= requirement:
                    status = "Met"
                else:
                    status = "Contradicted"

        elif requirement_type == "degree":

            if resume_degree is not None:

                if resume_degree >= requirement:
                    status = "Met"
                else:
                    status = "Contradicted"

        results.append({
            "requirement": requirement,
            "type": requirement_type,
            "importance": importance,
            "status": status,
        })

    return results
