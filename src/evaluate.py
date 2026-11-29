
import joblib
import pandas as pd

from sklearn.metrics import (
    accuracy_score,
    balanced_accuracy_score,
    classification_report,
    confusion_matrix,
    f1_score,
)


HOLDOUT_PATH = "data/processed/holdout_features.csv"

MODELS = {
    "Logistic Regression": "models/logistic_regression_model.joblib",
    "LightGBM": "models/lightgbm_model.joblib",
}


def evaluate_model(name, model_path, df):
    saved = joblib.load(model_path)

    model = saved["model"]
    feature_columns = saved["feature_columns"]

    X_test = df[feature_columns]
    y_test = df["label"]

    predictions = model.predict(X_test)

    metrics = {
        "Model": name,
        "Accuracy": accuracy_score(y_test, predictions),
        "Balanced Accuracy": balanced_accuracy_score(
            y_test, predictions
        ),
        "Macro F1": f1_score(
            y_test, predictions, average="macro"
        ),
    }

    print(f"\n{'=' * 15} {name} {'=' * 15}")

    print(f"Accuracy:          {metrics['Accuracy']:.4f}")
    print(f"Balanced accuracy: {metrics['Balanced Accuracy']:.4f}")
    print(f"Macro F1:          {metrics['Macro F1']:.4f}")

    print("\nClassification Report:")

    print(
        classification_report(
            y_test,
            predictions,
            labels=[0, 1, 2],
            target_names=[
                "Poor Match",
                "Potential Match",
                "Good Match",
            ],
            zero_division=0,
        )
    )

    print("\nConfusion Matrix:")

    print(
        pd.DataFrame(
            confusion_matrix(y_test, predictions, labels=[0, 1, 2]),
            index=["Actual Poor", "Actual Potential", "Actual Good"],
            columns=[
                "Predicted Poor",
                "Predicted Potential",
                "Predicted Good",
            ],
        )
    )

    return metrics, predictions


def main():
    print("Loading holdout data...")

    df = pd.read_csv(HOLDOUT_PATH)

    print(f"Holdout samples: {len(df)}")

    results = []

    for name, path in MODELS.items():
        metrics, predictions = evaluate_model(name, path, df)

        results.append(metrics)

        output = df[
            ["pair_id", "resume_id", "jd_id", "label"]
        ].copy()

        output["predicted_label"] = predictions
        output["correct"] = (
            output["label"] == output["predicted_label"]
        )

        safe_name = name.lower().replace(" ", "_")

        output.to_csv(
            f"data/processed/{safe_name}_holdout_predictions.csv",
            index=False,
        )

    comparison = pd.DataFrame(results)

    comparison.to_csv(
        "data/processed/model_comparison.csv",
        index=False,
    )

    print("\n========== MODEL COMPARISON ==========")
    print(comparison.to_string(index=False))

    print("\nComparison saved to:")
    print("data/processed/model_comparison.csv")


if __name__ == "__main__":
    main()

