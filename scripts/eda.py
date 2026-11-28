from src.data_loader import load_dataset
import pandas as pd
# Load training dataset
train_df = load_dataset("data/processed/train_pairs.csv")

print("\nFIRST FIVE RECORDS")
print(train_df.head())

print("\nDATASET SHAPE")
print(train_df.shape)

print("\nDATASET INFORMATION")
train_df.info()

print("\nSTATISTICAL SUMMARY")
print(train_df.describe())


# 1. Class distribution
print("\nCLASS DISTRIBUTION")
print(train_df["label"].value_counts().sort_index())

# 2. Class distribution in percentage
print("\nCLASS DISTRIBUTION (%)")
print(
    train_df["label"]
    .value_counts(normalize=True)
    .sort_index()
    .mul(100)
)

# 3. Job role distribution
print("\nJOB ROLE DISTRIBUTION")
print(train_df["role"].value_counts())

# 4. Experience distribution
print("\nEXPERIENCE DISTRIBUTION")
print(train_df["years_exp"].describe())

# 5. Role vs label relationship
print("\nROLE VS LABEL")
print(
    pd.crosstab(
        train_df["role"],
        train_df["label"]
    )
)


# 6. Experience grouped by label
print("\nEXPERIENCE BY LABEL")
print(
    train_df.groupby("label")["years_exp"]
    .agg(["min", "max", "mean", "count"])
)

# 7. Match score grouped by label
print("\nMATCH SCORE BY LABEL")
print(
    train_df.groupby("label")["match_score"]
    .agg(["min", "max", "mean", "count"])
)

# 8. Number of unique job descriptions
print("\nUNIQUE JOB DESCRIPTIONS")
print(train_df["job_description"].nunique())

# 9. Number of unique resumes
print("\nUNIQUE RESUME TEXTS")
print(train_df["resume_text"].nunique())

# 10. Role-wise label percentages
print("\nROLE-WISE LABEL DISTRIBUTION (%)")
print(
    pd.crosstab(
        train_df["role"],
        train_df["label"],
        normalize="index"
    ).mul(100).round(2)
)
