
import joblib
import pandas as pd

from src.requirements import extract_requirements
from src.matcher import match_requirements
from src.features import extract_features


def main():
    predictions = pd.read_csv(
        "data/processed/holdout_predictions.csv"
    )
    holdout = pd.read_csv(
        "data/processed/holdout_test.csv"
    )

    errors = predictions[predictions["correct"] == False]

    row = errors.merge(
        holdout,
        on=["pair_id", "resume_id", "jd_id"],
        suffixes=("_prediction", "_original"),
    ).iloc[0]

    resume = row["resume_text"]
    jd = row["job_description"]

    requirements = extract_requirements(jd)
    matches = match_requirements(resume, requirements)

    saved = joblib.load("models/smarthire_model.joblib")
    vectorizer = joblib.load("models/tfidf_vectorizer.joblib")

    features = extract_features(
        resume,
        jd,
        matches,
        vectorizer,
    )

    X = pd.DataFrame(
        [features],
        columns=saved["feature_columns"],
    )

    probabilities = saved["model"].predict_proba(X)[0]
    classes = saved["model"].named_steps["classifier"].classes_

    print("ACTUAL LABEL:", row["label_original"])
    print("PREDICTED LABEL:", row["predicted_label"])

    print("\nREQUIREMENT MATCHING:")
    for match in matches:
        print(match)

    print("\nFEATURE VALUES:")
    for name, value in features.items():
        print(f"{name}: {value}")

    print("\nCLASS PROBABILITIES:")
    for label, probability in zip(classes, probabilities):
        print(f"Class {label}: {probability:.4f}")


if __name__ == "__main__":
    main()
