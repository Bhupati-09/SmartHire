
from pathlib import Path

import joblib
import pandas as pd

from src.requirements import extract_requirements
from src.matcher import match_requirements
from src.features import extract_features


HOLDOUT_PATH = "data/processed/holdout_test.csv"
OUTPUT_PATH = "data/processed/holdout_features.csv"
VECTORIZER_PATH = "models/tfidf_vectorizer.joblib"


def main():
    print("Loading holdout dataset...")

    df = pd.read_csv(HOLDOUT_PATH)

    # Load the vectorizer fitted on training documents.
    vectorizer = joblib.load(VECTORIZER_PATH)

    records = []

    print(f"Processing {len(df)} holdout pairs...")

    for index, row in df.iterrows():
        resume_text = row["resume_text"]
        jd_text = row["job_description"]

        requirements = extract_requirements(jd_text)

        match_results = match_requirements(
            resume_text,
            requirements
        )

        features = extract_features(
            resume_text,
            jd_text,
            match_results,
            vectorizer
        )

        record = {
            "pair_id": row["pair_id"],
            "resume_id": row["resume_id"],
            "jd_id": row["jd_id"],
            "label": row["label"],
            **features,
        }

        records.append(record)

        if (index + 1) % 25 == 0:
            print(f"Processed {index + 1}/{len(df)}")

    feature_df = pd.DataFrame(records)

    Path("data/processed").mkdir(parents=True, exist_ok=True)

    feature_df.to_csv(OUTPUT_PATH, index=False)

    print("\nHoldout feature extraction complete!")
    print(f"Feature matrix shape: {feature_df.shape}")
    print(f"Saved to: {OUTPUT_PATH}")

    print("\nMissing values:")
    print(feature_df.isnull().sum())


if __name__ == "__main__":
    main()
