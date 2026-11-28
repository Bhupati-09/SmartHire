
import pandas as pd
from pathlib import Path

# Existing synthetic holdout dataset
INPUT_FILE = Path("data/processed/holdout_test.csv")

# New manual review directory
OUTPUT_DIR = Path("data/holdout")
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

OUTPUT_FILE = OUTPUT_DIR / "manual_review.csv"

# Load existing holdout
df = pd.read_csv(INPUT_FILE)

# Select 10 examples from each original class.
# Original labels are used only to create a balanced review sample.
review_samples = (
    df.groupby("label", group_keys=False)
      .sample(n=10, random_state=42)
      .sample(frac=1, random_state=42)
      .reset_index(drop=True)
)

# Prepare review sheet without revealing original labels or scores
review = review_samples[
    [
        "pair_id",
        "role",
        "job_description",
        "resume_text",
        "years_exp",
        "education"
    ]
].copy()

# Fields for independent human review
review["reviewer_label"] = ""
review["reviewer_reason"] = ""
review["confidence"] = ""

# Save
review.to_csv(OUTPUT_FILE, index=False)

print("Manual review sheet created successfully!")
print("File:", OUTPUT_FILE)
print("Total examples:", len(review))
print("\nReview these columns:")
print(review.columns.tolist())
