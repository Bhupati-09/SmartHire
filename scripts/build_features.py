
from pathlib import Path

import joblib
import pandas as pd

from src.requirements import extract_requirements
from src.matcher import match_requirements
from src.features import extract_features
from src.similarity import fit_tfidf


# Input and output paths
TRAIN_PATH = "data/processed/train_pairs.csv"
OUTPUT_PATH = "data/processed/train_features.csv"
VECTORIZER_PATH = "models/tfidf_vectorizer.joblib"


def main():
    print("Loading training dataset...")

    df = pd.read_csv(TRAIN_PATH)

    print(f"Training pairs: {len(df)}")

    # Fit TF-IDF using training documents only.
    training_documents = (
        df["resume_text"].fillna("").tolist()
        + df["job_description"].fillna("").tolist()
    )

    print("Fitting TF-IDF vectorizer...")

    vectorizer = fit_tfidf(training_documents)

    # Save the fitted vectorizer for future predictions.
    Path("models").mkdir(parents=True, exist_ok=True)
    joblib.dump(vectorizer, VECTORIZER_PATH)

    print("Extracting features...")

    records = []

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

        # Keep identifiers and target label separate from features.
        record = {
            "pair_id": row["pair_id"],
            "resume_id": row["resume_id"],
            "jd_id": row["jd_id"],
            "label": row["label"],
            **features,
        }

        records.append(record)

        if (index + 1) % 50 == 0:
            print(f"Processed {index + 1}/{len(df)} pairs")

    # Save the complete feature matrix.
    feature_df = pd.DataFrame(records)

    feature_df.to_csv(OUTPUT_PATH, index=False)

    print("\nFeature extraction complete!")
    print(f"Feature matrix shape: {feature_df.shape}")
    print(f"Saved features to: {OUTPUT_PATH}")
    print(f"Saved vectorizer to: {VECTORIZER_PATH}")

    print("\nLabel distribution:")
    print(feature_df["label"].value_counts().sort_index())

    print("\nMissing values per feature:")
    print(feature_df.isnull().sum())


if __name__ == "__main__":
    main()
