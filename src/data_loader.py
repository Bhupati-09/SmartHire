
from pathlib import Path
import pandas as pd

REQUIRED_COLUMNS = {
    "pair_id",
    "role",
    "job_description",
    "resume_text",
    "years_exp",
    "education",
    "match_score",
    "label"
}

VALID_LABELS = {0, 1, 2}


def load_dataset(file_path: str) -> pd.DataFrame:
    """
    Load a CSV dataset and validate its structure.
    """

    path = Path(file_path)

    if not path.exists():
        raise FileNotFoundError(f"Dataset not found: {path}")

    df = pd.read_csv(path)

    validate_dataset(df, path.name)

    return df


def validate_dataset(df: pd.DataFrame, dataset_name: str) -> None:
    """
    Validate the structure and basic quality of a dataset.
    """

    errors = []

    # 1. Check whether the dataset is empty
    if df.empty:
        errors.append("Dataset is empty.")

    # 2. Check required columns
    missing_columns = REQUIRED_COLUMNS - set(df.columns)

    if missing_columns:
        errors.append(f"Missing columns: {sorted(missing_columns)}")

    # 3. Check missing values
    missing_values = df.isnull().sum()
    missing_values = missing_values[missing_values > 0]

    if not missing_values.empty:
        errors.append(
            f"Missing values found: {missing_values.to_dict()}"
        )

    # 4. Check duplicate IDs
    if "pair_id" in df.columns:
        if df["pair_id"].duplicated().any():
            errors.append("Duplicate pair_id values found.")

    # 5. Check valid labels
    if "label" in df.columns:
        invalid_labels = set(df["label"].dropna().unique()) - VALID_LABELS

        if invalid_labels:
            errors.append(f"Invalid labels found: {invalid_labels}")

    # 6. Raise errors if any checks fail
    if errors:
        raise ValueError(
            f"Validation failed for {dataset_name}: {errors}"
        )

    print(f"Validation successful: {dataset_name}")
