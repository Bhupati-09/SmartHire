
from src.extractors import (
    extract_skills,
    extract_years,
    extract_degree,
)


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
                status = "Met"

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
