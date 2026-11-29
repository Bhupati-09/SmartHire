
import joblib
import pandas as pd

from sklearn.metrics import (
    accuracy_score,
    balanced_accuracy_score,
    classification_report,
    confusion_matrix,
    f1_score,
)


FEATURE_PATH = "data/processed/holdout_features.csv"
MODEL_PATH = "models/smarthire_model.joblib"


def main():
    print("Loading model and holdout data...")

    saved = joblib.load(MODEL_PATH)
    model = saved["model"]
    feature_columns = saved["feature_columns"]

    df = pd.read_csv(FEATURE_PATH)

    X_test = df[feature_columns]
    y_test = df["label"]

    print(f"Holdout samples: {len(X_test)}")

    print("\nGenerating predictions...")

    predictions = model.predict(X_test)

    # Overall metrics
    accuracy = accuracy_score(y_test, predictions)
    balanced_accuracy = balanced_accuracy_score(
        y_test, predictions
    )
    macro_f1 = f1_score(
        y_test, predictions, average="macro"
    )

    print("\n========== HOLDOUT RESULTS ==========")

    print(f"Accuracy:          {accuracy:.4f}")
    print(f"Balanced accuracy: {balanced_accuracy:.4f}")
    print(f"Macro F1-score:    {macro_f1:.4f}")

    print("\n========== CLASSIFICATION REPORT ==========")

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

    print("\n========== CONFUSION MATRIX ==========")

    matrix = confusion_matrix(
        y_test,
        predictions,
        labels=[0, 1, 2],
    )

    print(
        pd.DataFrame(
            matrix,
            index=["Actual Poor", "Actual Potential", "Actual Good"],
            columns=["Predicted Poor", "Predicted Potential", "Predicted Good"],
        )
    )

    # Save predictions for error analysis.
    results = df[
        ["pair_id", "resume_id", "jd_id", "label"]
    ].copy()

    results["predicted_label"] = predictions
    results["correct"] = (
        results["label"] == results["predicted_label"]
    )

    results.to_csv(
        "data/processed/holdout_predictions.csv",
        index=False,
    )

    print("\nPredictions saved to:")
    print("data/processed/holdout_predictions.csv")


if __name__ == "__main__":
    main()
