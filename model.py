def predict(skills_text: str, years_exp: float, education: str) -> dict:
    """
    Phase 1 placeholder prediction pipeline for SmartHire.
    Replace with trained ML/NLP model in Phase 2.
    """
    # Simple keyword & experience heuristic for skeleton testing
    target_skills = ["python", "sql", "machine learning", "streamlit", "data", "git"]
    skills_lower = skills_text.lower()
    matched_skills = [skill for skill in target_skills if skill in skills_lower]

    edu_bonus = {"Bachelors": 5.0, "Masters": 10.0, "PhD": 15.0}.get(education, 0.0)
    raw_score = (len(matched_skills) * 12.0) + (years_exp * 5.0) + edu_bonus
    match_percentage = round(min(raw_score, 99.0), 1)

    decision = "Shortlisted" if match_percentage >= 60.0 else "Needs Review"

    return {
        "decision": decision,
        "match_score": match_percentage,
        "matched_skills": matched_skills,
        "experience_years": years_exp
    }