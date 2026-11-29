
from pathlib import Path

import joblib
import pandas as pd

from sklearn.impute import SimpleImputer
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler


FEATURE_PATH = "data/processed/train_features.csv"
MODEL_PATH = "models/smarthire_model.joblib"


def main():
    print("Loading training features...")

    df = pd.read_csv(FEATURE_PATH)

    # Metadata and labels must not be model inputs.
    excluded_columns = [
        "pair_id",
        "resume_id",
        "jd_id",
        "label",
    ]

    feature_columns = [
        column for column in df.columns
        if column not in excluded_columns
    ]

    X = df[feature_columns]
    y = df["label"]

    print(f"Training samples: {len(X)}")
    print(f"Number of features: {len(feature_columns)}")

    # Build preprocessing and model pipeline.
    model = Pipeline([
        (
            "imputer",
            SimpleImputer(
                strategy="median",
                add_indicator=True,
            ),
        ),
        (
            "scaler",
            StandardScaler(),
        ),
        (
            "classifier",
            LogisticRegression(
                max_iter=2000,
                random_state=42,
            ),
        ),
    ])

    print("\nTraining Logistic Regression...")

    model.fit(X, y)

    # This is training accuracy, not final evaluation accuracy.
    training_accuracy = model.score(X, y)

    print("\nTraining complete!")
    print(f"Training accuracy: {training_accuracy:.4f}")

    # Save the model and its expected feature order together.
    Path("models").mkdir(parents=True, exist_ok=True)

    joblib.dump(
        {
            "model": model,
            "feature_columns": feature_columns,
        },
        MODEL_PATH,
    )

    print(f"Model saved to: {MODEL_PATH}")

    print("\nClasses learned:")
    print(model.named_steps["classifier"].classes_)


if __name__ == "__main__":
    main()
