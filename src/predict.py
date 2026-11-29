
import joblib
import pandas as pd

from src.requirements import extract_requirements
from src.matcher import match_requirements
from src.features import extract_features


MODEL_PATH = "models/smarthire_model.joblib"
VECTORIZER_PATH = "models/tfidf_vectorizer.joblib"


def predict_candidate(resume_text: str, jd_text: str) -> dict:
    """
    Predict candidate suitability and generate an explainable result.
    """

    saved = joblib.load(MODEL_PATH)
    model = saved["model"]
    feature_columns = saved["feature_columns"]

    vectorizer = joblib.load(VECTORIZER_PATH)

    requirements = extract_requirements(jd_text)

    matches = match_requirements(resume_text, requirements)

    features = extract_features(
        resume_text,
        jd_text,
        matches,
        vectorizer
    )

    X = pd.DataFrame([features], columns=feature_columns)

    probabilities = model.predict_proba(X)[0]
    classes = model.named_steps["classifier"].classes_

    probability_map = {
        int(label): float(probability)
        for label, probability in zip(classes, probabilities)
    }

    poor_probability = probability_map.get(0, 0.0)
    potential_probability = probability_map.get(1, 0.0)
    good_probability = probability_map.get(2, 0.0)

    score = 100 * (
        good_probability + 0.5 * potential_probability
    )

    predicted_label = int(model.predict(X)[0])

    suitability = {
        0: "Poor Match",
        1: "Potential Match",
        2: "Good Match",
    }[predicted_label]

    top_class_probability = probability_map[predicted_label]

    matched_skills = [
        item["requirement"]
        for item in matches
        if item["type"] == "skill"
        and item["status"] == "Met"
    ]

    mentioned_skills = [
        item["requirement"]
        for item in matches
        if item["type"] == "skill"
        and item["status"] == "Mentioned"
    ]

    missing_mandatory = [
        item["requirement"]
        for item in matches
        if item["importance"] == "mandatory"
        and item["status"] == "Not mentioned"
    ]

    contradicted = [
        item["requirement"]
        for item in matches
        if item["status"] == "Contradicted"
    ]

    experience_requirements = [
        item for item in matches
        if item["type"] == "experience"
    ]

    degree_requirements = [
        item for item in matches
        if item["type"] == "degree"
    ]

    experience_assessment = (
        experience_requirements[0]["status"]
        if experience_requirements
        else "No experience requirement found"
    )

    degree_assessment = (
        degree_requirements[0]["status"]
        if degree_requirements
        else "No degree requirement found"
    )

    return {
        "score": round(score, 2),
        "suitability": suitability,
        "predicted_label": predicted_label,
        "top_class_probability": round(
            top_class_probability, 4
        ),
        "probabilities": {
            "poor_match": round(poor_probability, 4),
            "potential_match": round(potential_probability, 4),
            "good_match": round(good_probability, 4),
        },
        "matched_skills": matched_skills,
        "mentioned_skills": mentioned_skills,
        "missing_mandatory": missing_mandatory,
        "contradicted": contradicted,
        "experience_years": features["resume_experience_years"],
        "experience_assessment": experience_assessment,
        "degree_level": features["resume_degree_level"],
        "degree_assessment": degree_assessment,
        "requirements": matches,
    }
