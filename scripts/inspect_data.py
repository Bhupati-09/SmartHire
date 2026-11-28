
import pandas as pd

# Load generated datasets
train = pd.read_csv("data/processed/train_pairs.csv")
test = pd.read_csv("data/processed/holdout_test.csv")

print("\n========== DATASET OVERVIEW ==========")

print("\nTraining shape:", train.shape)
print("Testing shape:", test.shape)

print("\n========== TRAINING DATA ==========")

print(train.head(5).to_string(index=False))

print("\n========== MISSING VALUES ==========")

print(train.isnull().sum())

print("\n========== LABEL DISTRIBUTION ==========")

print(train["label"].value_counts().sort_index())

print("\n========== JOB ROLE DISTRIBUTION ==========")

print(train["role"].value_counts())

print("\n========== EXPERIENCE STATISTICS ==========")

print(train["years_exp"].describe())

print("\n========== DUPLICATE PAIRS ==========")

print(
    train.duplicated(
        subset=["resume_text", "job_description"]
    ).sum()
)

print("\nDataset inspection completed!")
