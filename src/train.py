
from pathlib import Path

import joblib
import pandas as pd

from lightgbm import LGBMClassifier
from sklearn.impute import SimpleImputer
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler


FEATURE_PATH = "data/processed/train_features.csv"


def get_feature_columns(df):
    excluded_columns = [
        "pair_id",
        "resume_id",
        "jd_id",
        "label",
    ]

    return [
        column
        for column in df.columns
        if column not in excluded_columns
    ]


def main():
    print("Loading training features...")

    df = pd.read_csv(FEATURE_PATH)

    feature_columns = get_feature_columns(df)

    X = df[feature_columns]
    y = df["label"]

    print(f"Training samples: {len(X)}")
    print(f"Number of features: {len(feature_columns)}")
    print(f"Feature columns: {feature_columns}")

    Path("models").mkdir(parents=True, exist_ok=True)

    models = {
        "Logistic Regression": Pipeline([
            (
                "imputer",
                SimpleImputer(
                    strategy="median",
                    add_indicator=True,
                ),
            ),
            ("scaler", StandardScaler()),
            (
                "classifier",
                LogisticRegression(
                    max_iter=2000,
                    random_state=42,
                ),
            ),
        ]),

        "LightGBM": Pipeline([
            (
                "imputer",
                SimpleImputer(strategy="median"),
            ),
            (
                "classifier",
                LGBMClassifier(
                    objective="multiclass",
                    num_class=3,
                    n_estimators=200,
                    learning_rate=0.03,
                    num_leaves=7,
                    max_depth=-1,
                    min_child_samples=10,
                    subsample=0.9,
                    subsample_freq=1,
                    colsample_bytree=0.9,
                    reg_lambda=1.0,
                    random_state=42,
                    verbosity=-1,
                    n_jobs=-1,
                ),
            ),
        ]),
    }

    artifact_paths = {
        "Logistic Regression":
            "models/logistic_regression_model.joblib",
        "LightGBM":
            "models/lightgbm_model.joblib",
    }

    for name, model in models.items():
        print(f"\nTraining {name}...")

        model.fit(X, y)

        training_accuracy = model.score(X, y)

        saved = {
            "model": model,
            "feature_columns": feature_columns,
            "model_name": name,
        }

        joblib.dump(saved, artifact_paths[name])

        print(f"{name} training accuracy: {training_accuracy:.4f}")
        print(f"Saved: {artifact_paths[name]}")

        # Keep the existing application compatible.
        if name == "Logistic Regression":
            joblib.dump(
                saved,
                "models/smarthire_model.joblib",
            )

    print("\nBoth models trained successfully!")
    print("Classes: Poor (0), Potential (1), Good (2)")


if __name__ == "__main__":
    main()

