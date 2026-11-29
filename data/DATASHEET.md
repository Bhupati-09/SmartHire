# SmartHire Dataset Datasheet

## 1. Dataset Overview

This dataset contains synthetic resume and job-description pairs
for experimenting with resume-job matching.

It was generated programmatically using:
scripts/generate_data.py

The dataset contains 600 resume-JD pairs.

## 2. Dataset Composition

- Total pairs: 600
- Unique job descriptions: 60
- Job roles: 3
- Candidates per job description: 10
- Training pairs: 480
- Holdout pairs: 120

### Job roles

1. Data Scientist
2. Frontend Developer
3. Backend Engineer

## 3. Labels

The target variable is `label`.

- 0: Mismatch / Not Suitable
- 1: Partial match / Potential
- 2: Strong match / Good

The labels are generated using predefined scenarios and
are not human-annotated hiring decisions.

## 4. Train and Holdout Split

The dataset is split by unique job description IDs (`jd_id`).

- Training: 48 unique job descriptions
- Holdout: 12 unique job descriptions

No job description ID or resume ID is shared between
the training and holdout datasets.

The random seed is fixed at 42 for reproducibility.

## 5. Synthetic Data Generation

Resumes and job descriptions are generated from predefined
role-specific skills, experience requirements, education
levels, and text templates.

The data does not represent real candidates or employers.

## 6. Limitations

- The dataset is synthetic and relatively small.
- Only three job role families are represented.
- Labels are rule-generated rather than human-annotated.
- Resume language is simpler than real-world resumes.
- Real-world hiring performance cannot be inferred from
  results on this dataset.

## 7. Intended Use

This dataset is intended for educational experimentation,
feature engineering, model development, and evaluation
of resume-job matching approaches.

It must not be used to make actual hiring decisions.
