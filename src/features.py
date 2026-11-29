
from src.similarity import calculate_tfidf_similarity
from src.semantic_similarity import calculate_semantic_similarity

from src.extractors import (
    extract_skills,
    extract_years,
    extract_degree,
)


def calculate_percentage(met: int, total: int) -> float:
    """Calculate the percentage of requirements satisfied."""
    if total == 0:
        return 0.0

    return round(met / total, 2)


def extract_features(
    resume_text: str,
    jd_text: str,
    match_results: list,
    tfidf_vectorizer
) -> dict:
    """Convert resume and requirement matching results into numeric features."""

    mandatory = [
        item for item in match_results
        if item["importance"] == "mandatory"
    ]

    preferred = [
        item for item in match_results
        if item["importance"] == "preferred"
    ]

    mandatory_met = sum(
        item["status"] == "Met" for item in mandatory
    )

    preferred_met = sum(
        item["status"] == "Met" for item in preferred
    )

    mandatory_mentioned = sum(
        item["status"] == "Mentioned" for item in mandatory
    )

    preferred_mentioned = sum(
        item["status"] == "Mentioned" for item in preferred
    )

    required_experience = [
        item["requirement"]
        for item in match_results
        if item["type"] == "experience"
        and item["importance"] == "mandatory"
    ]

    required_degrees = [
        item["requirement"]
        for item in match_results
        if item["type"] == "degree"
        and item["importance"] == "mandatory"
    ]

    resume_years = extract_years(resume_text)
    resume_degree = extract_degree(resume_text)

    experience_gap = None
    if resume_years is not None and required_experience:
        experience_gap = max(
            0.0, max(required_experience) - resume_years
        )

    degree_gap = None
    if resume_degree is not None and required_degrees:
        degree_gap = max(
            0, max(required_degrees) - resume_degree
        )

    # Similarity features
    tfidf_similarity = calculate_tfidf_similarity(
        resume_text,
        jd_text,
        tfidf_vectorizer
    )

    semantic_similarity = calculate_semantic_similarity(
        resume_text,
        jd_text
    )

    features = {
        "mandatory_met_percentage": calculate_percentage(
            mandatory_met, len(mandatory)
        ),

        "preferred_met_percentage": calculate_percentage(
            preferred_met, len(preferred)
        ),

        "mandatory_contradicted_count": sum(
            item["status"] == "Contradicted" for item in mandatory
        ),

        "mandatory_not_mentioned_count": sum(
            item["status"] == "Not mentioned" for item in mandatory
        ),

        "mandatory_mentioned_count": mandatory_mentioned,

        "preferred_met_count": preferred_met,

        "preferred_mentioned_count": preferred_mentioned,

        "resume_skill_count": len(extract_skills(resume_text)),

        "resume_experience_years": resume_years,

        "resume_degree_level": resume_degree,

        "experience_missing": int(resume_years is None),

        "degree_missing": int(resume_degree is None),

        "experience_gap": experience_gap,

        "degree_gap": degree_gap,

        "tfidf_similarity": tfidf_similarity,

        "semantic_similarity": semantic_similarity,
    }

    return features
