from sklearn.model_selection import GroupShuffleSplit


def split_by_group(
    df,
    group_column="jd_id",
    test_size=0.2,
    random_state=42,
):
    """
    Split data by groups so the same group cannot appear
    in both training and test datasets.
    """

    if group_column not in df.columns:
        raise ValueError(f"Missing column: {group_column}")

    if df[group_column].isna().any():
        raise ValueError(f"{group_column} contains missing values")

    if not 0 < test_size < 1:
        raise ValueError("test_size must be between 0 and 1")

    splitter = GroupShuffleSplit(
        n_splits=1,
        test_size=test_size,
        random_state=random_state,
    )

    train_indices, test_indices = next(
        splitter.split(df, groups=df[group_column])
    )

    train_df = df.iloc[train_indices].copy()
    test_df = df.iloc[test_indices].copy()

    # Remove training rows if their resume IDs also occur in test.
    if "resume_id" in df.columns:
        test_resume_ids = set(test_df["resume_id"])
        train_df = train_df[
            ~train_df["resume_id"].isin(test_resume_ids)
        ].copy()
        # Validate that no groups overlap.
    assert set(train_df[group_column]).isdisjoint(
        set(test_df[group_column])
    )

    if "resume_id" in df.columns:
        assert set(train_df["resume_id"]).isdisjoint(
            set(test_df["resume_id"])
        )
    return train_df, test_df
