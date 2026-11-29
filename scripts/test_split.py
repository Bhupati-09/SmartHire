import pandas as pd
from sklearn.model_selection import train_test_split

from src.split import split_by_group


df = pd.read_csv("data/processed/train_pairs.csv")

# Method 1: Ordinary random row split
random_train, random_test = train_test_split(
    df,
    test_size=0.2,
    random_state=42,
)

# Method 2: Group-based JD split
group_train, group_test = split_by_group(
    df,
    group_column="jd_id",
    test_size=0.2,
    random_state=42,
)


def show_overlap(name, train, test):
    shared_jds = set(train["jd_id"]) & set(test["jd_id"])
    shared_resumes = set(train["resume_id"]) & set(test["resume_id"])

    print(f"\n{name}")
    print("-" * 35)
    print("Training rows:", len(train))
    print("Test rows:", len(test))
    print("Training JDs:", train["jd_id"].nunique())
    print("Test JDs:", test["jd_id"].nunique())
    print("Shared JDs:", len(shared_jds))
    print("Shared resumes:", len(shared_resumes))


show_overlap("RANDOM ROW SPLIT", random_train, random_test)
show_overlap("GROUP-BASED SPLIT", group_train, group_test)

# Group split must have zero overlap.
assert set(group_train["jd_id"]).isdisjoint(set(group_test["jd_id"]))
assert set(group_train["resume_id"]).isdisjoint(set(group_test["resume_id"]))

print("\nAll group split checks passed!")
