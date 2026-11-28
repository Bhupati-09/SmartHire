
## Exploratory Data Analysis — 29 November 2026

### Dataset overview
- Training records: 320
- Features/columns: 8
- Missing values: 0
- Unique job descriptions: 3
- Unique resume texts: 317

### Class distribution
- Poor match (0): 116 (36.25%)
- Partial match (1): 102 (31.875%)
- Strong match (2): 102 (31.875%)

### Key observations
1. The dataset has a reasonably balanced class distribution.
2. Backend Engineer has the highest number of training records (124).
3. Average candidate experience is approximately 2.50 years.
4. Strong-match candidates have higher average experience.
5. Match-score ranges are completely separated by class.
6. Only three unique job-description templates exist.
7. Three resume texts are repeated in the training dataset.
8. Frontend Developer has a lower proportion of partial-match examples.

### Decisions
- Exclude match_score from model input features.
- Exclude pair_id from model input features.
- Investigate performance separately for each job role.
- Evaluate generalization beyond the three available job-description templates.
- Treat the current dataset as synthetic and its results as preliminary.

### Limitations
The dataset contains only three job-description templates and synthetic labels. It may not represent the complexity of real recruitment decisions.
