<div align="center">

# 🎯 SmartHire

### Explainable Resume–Job Suitability Evaluation

*Every job requirement is checked against the resume as
**Met**, **Mentioned**, **Not mentioned** or **Contradicted**.
A Logistic Regression model uses the resulting features to
generate an explainable candidate suitability score.*

![Python](https://img.shields.io/badge/Python-3.11%20%7C%203.12-3776AB?logo=python&logoColor=white)
![scikit-learn](https://img.shields.io/badge/scikit--learn-ML-F7931E?logo=scikitlearn&logoColor=white)
![Streamlit](https://img.shields.io/badge/Streamlit-UI-FF4B4B?logo=streamlit&logoColor=white)
![Status](https://img.shields.io/badge/Status-Prototype-blue)
![Use](https://img.shields.io/badge/Use-Decision%20Support%20Only-orange)

**Built for the CampusPe AI/ML Internship Technical Assignment**

</div>

---

> [!IMPORTANT]
> SmartHire is a decision-support prototype, not an automated
> hiring decision-maker. Its score is a ranking index derived
> from model probabilities, not a probability of being hired.
> The model probabilities have not been calibrated.
> Every result requires human review.

## 📑 Table of Contents

- [Why this approach](#-why-this-approach)
- [Key features](#-key-features)
- [System architecture](#-system-architecture)
- [How a requirement is judged](#-how-a-requirement-is-judged)
- [Training pipeline](#-training-pipeline)
- [Technology stack](#-technology-stack)
- [Repository layout](#-repository-layout)
- [Setup](#-setup)
- [Run the app](#-run-the-app)
- [Use `predict_candidate()`](#-use-predict_candidate)
- [Score and label definition](#-score-and-label-definition)
- [Dataset](#-dataset)
- [Experiments and results](#-experiments-and-results)
- [Testing and reliability](#-testing-and-reliability)
- [Assignment coverage map](#-assignment-coverage-map)
- [Assumptions and limitations](#-assumptions-and-limitations)
- [Responsible use](#-responsible-use)
- [AI usage disclosure](#-ai-usage-disclosure)
- [Reproducibility](#-reproducibility)

---

## 💡 Why this approach

Most resume matchers compare keywords or embeddings between two texts. That has three well-known failure modes, and SmartHire is designed around them.

| Problem | What goes wrong | How SmartHire handles it |
|---|---|---|
| **Missing ≠ mismatch** | "No degree mentioned" is treated the same as "has no degree" | Unknown values are stored as `None`, never `0`, and requirements receive distinct statuses |
| **Models that ignore the JD** | A model can rate an unrelated resume as a good fit | Requirement-match and resume/JD similarity features explicitly incorporate the job description |
| **Leaky evaluation** | The same JD appears in both train and test, inflating scores | Group split by JD ID keeps the holdout JDs separate from training |

---

## ✨ Key features

- **Requirement checklist:** splits the JD into individual requirements and tags each as *mandatory* or *preferred*.
- **Four-state judgement:** skills are `Met`, `Mentioned`, `Not mentioned` or `Contradicted`.
- **Skill normalization:** aliases map to canonical vocabulary entries; TF-IDF and semantic similarity are also included as model features.
- **Structured extraction:** skills (with synonyms), years of experience, and degree level.
- **Learned score:** a Logistic Regression classifier over 16 numerical features.
- **Inspectable output:** requirement statuses and class probabilities are returned for human review.
- **Free and local:** no paid API and no external LLM calls.

---

## 🏗️ System architecture

```mermaid
flowchart LR
    subgraph IN["📥 INPUT"]
        R["📄 Resume<br/>text"]
        J["📋 Job description<br/>text"]
    end

    subgraph PRE["🧹 PREPROCESSING"]
        P1["cleaning.py<br/>normalise text"]
    end

    subgraph EXT["🔎 EXTRACTION"]
        E1["extractors.py<br/>skills, years, degree"]
        E2["requirements.py<br/>split JD, tag mandatory<br/>or preferred"]
    end

    subgraph MATCH["⚖️ REQUIREMENT CHECKLIST"]
        M1["matcher.py<br/>skill evidence<br/>and numeric checks"]
        M2{{"Status per requirement"}}
        S1["✅ Met"]
        S2["📝 Mentioned"]
        S3["❔ Not mentioned"]
        S4["❌ Contradicted"]
    end

    subgraph ML["🧠 MACHINE LEARNING"]
        F["features.py<br/>16 numerical features per pair"]
        C["Logistic Regression<br/>classifier"]
        SC["Score 0-100<br/>and predicted class"]
    end

    subgraph OUT["📤 OUTPUT"]
        PR["predict.py<br/>JSON-serialisable dict"]
        UI["🖥️ Streamlit app.py"]
    end

    R --> P1
    J --> P1
    P1 --> E1
    P1 --> E2
    E1 --> M1
    E2 --> M1
    M1 --> M2
    M2 --> S1 & S2 & S3 & S4
    S1 & S2 & S3 & S4 --> F
    E1 --> F
    F --> C --> SC --> PR --> UI
    classDef input fill:#E3F2FD,stroke:#1976D2,color:#0D47A1
    classDef proc fill:#F3E5F5,stroke:#8E24AA,color:#4A148C
    classDef match fill:#FFF8E1,stroke:#F9A825,color:#5D4037
    classDef ml fill:#E8F5E9,stroke:#2E7D32,color:#1B5E20
    classDef out fill:#FFEBEE,stroke:#C62828,color:#B71C1C
    class R,J input
    class P1,E1,E2 proc
    class M1,M2,S1,S2,S3,S4 match
    class F,C,SC ml
    class PR,UI out
```

### Module responsibilities

| Module | Responsibility |
|---|---|
| `src/data_loader.py` | Loads and validates dataset structure and labels |
| `src/cleaning.py` | Text normalization |
| `src/extractors.py` | Skills (vocabulary and synonyms), years of experience, degree level |
| `src/requirements.py` | JD → list of requirements, each tagged mandatory or preferred |
| `src/matcher.py` | Requirement matching with skill evidence, negation, and numeric checks |
| `src/similarity.py` | TF-IDF similarity; vectorizer fitted on training data |
| `src/semantic_similarity.py` | Resume/JD sentence-embedding similarity feature |
| `src/features.py` | Builds the 16 numerical model features |
| `src/split.py` | Reusable group-splitting helper |
| `src/train.py` | Trains and saves a Logistic Regression pipeline |
| `src/evaluate.py` | Holdout accuracy, balanced accuracy, macro-F1, report, and confusion matrix |
| `src/predict.py` | Public `predict_candidate(resume_text, jd_text)` |
| `app.py` | Text-input Streamlit interface calling `predict_candidate()` |

---

## ⚖️ How a requirement is judged

The key design decision: **absence of evidence is not evidence of absence.**

```mermaid
flowchart TD
    A(["JD requirement"]) --> B{"Numeric?<br/>years or degree"}

    B -- Yes --> C{"Resume states<br/>a value?"}
    C -- "No (None)" --> NM["❔ NOT MENTIONED"]
    C -- Yes --> D{"Meets the<br/>requirement?"}
    D -- Yes --> MET["✅ MET"]
    D -- No --> CON["❌ CONTRADICTED"]

    B -- "No (skill)" --> E{"Skill found in<br/>resume vocabulary?"}
    E -- No --> NM
    E -- Yes --> N{"Explicitly negated?"}
    N -- Yes --> NM
    N -- No --> P{"Practical evidence<br/>phrase found?"}
    P -- Yes --> MET
    P -- No --> MEN["📝 MENTIONED"]

    classDef met fill:#E8F5E9,stroke:#2E7D32,color:#1B5E20
    classDef men fill:#E3F2FD,stroke:#1976D2,color:#0D47A1
    classDef nm fill:#FFF8E1,stroke:#F9A825,color:#5D4037
    classDef con fill:#FFEBEE,stroke:#C62828,color:#B71C1C
    class MET met
    class MEN men
    class NM nm
    class CON con
```

| Example | Status | Why |
|---|---|---|
| JD wants 5 years, resume says 2 years | ❌ Contradicted | A stated value fails the requirement |
| JD wants 5 years, resume gives no dates | ❔ Not mentioned | Unknown, so it must not be treated as a failure |
| JD wants Python, resume says "Python developer" | ✅ Met | A configured practical-evidence phrase is found |
| JD wants SQL, resume says "SQL" without an evidence phrase | 📝 Mentioned | The skill appears but practical evidence is absent |
| JD wants Docker, resume says "no experience with Docker" | ❔ Not mentioned | Explicit negation prevents a positive match |
| JD wants Kubernetes, resume never mentions it | ❔ Not mentioned | No matching skill mention is found |

---

## 🔬 Training pipeline

```mermaid
flowchart LR
    D1["generate_data.py<br/>600 synthetic pairs"] --> D2["Grouped holdout split<br/>by job-description ID"]
    D2 --> D3["build_features.py<br/>fit TF-IDF on training text"]
    D3 --> D4["train.py<br/>Logistic Regression"]
    D3 --> D5["build_holdout_features.py<br/>reuse training vectorizer"]
    D4 --> D6["evaluate.py<br/>holdout metrics"]
    D5 --> D6
    D4 --> D7[("💾 models/<br/>joblib artifacts")]

    classDef data fill:#E3F2FD,stroke:#1976D2,color:#0D47A1
    classDef step fill:#F3E5F5,stroke:#8E24AA,color:#4A148C
    classDef final fill:#E8F5E9,stroke:#2E7D32,color:#1B5E20
    class D1,D7 data
    class D2,D3,D4,D5 step
    class D6 final
```

---

## 🧰 Technology stack

| Category | Technology | Purpose |
|---|---|---|
| Language | Python 3.11 / 3.12 | Core implementation |
| Data | pandas, NumPy | Synthetic data generation and feature tables |
| Classical NLP | Regex, TF-IDF (scikit-learn) | Cleaning, extraction, lexical similarity |
| Semantic NLP | `sentence-transformers` (`all-MiniLM-L6-v2`) | Resume/JD semantic-similarity feature |
| ML | scikit-learn | Logistic Regression classifier |
| UI | Streamlit | Text-input interface |
| Persistence | joblib | Model and vectorizer artifacts |
| Testing | Python assertion scripts | Focused extraction and matching checks |

> No paid API is required anywhere in this project.

---

## 📁 Repository layout

```text
SmartHire/
├── app.py                      # Streamlit text-input UI
├── requirements.txt
├── README.md
│
├── src/
│   ├── data_loader.py          # Validate dataset structure
│   ├── cleaning.py             # Text normalization
│   ├── extractors.py           # Skills, years, degree
│   ├── requirements.py         # JD -> requirement list
│   ├── matcher.py              # Requirement <-> resume evidence
│   ├── similarity.py           # TF-IDF similarity
│   ├── semantic_similarity.py  # Resume/JD embedding similarity
│   ├── features.py             # 16 model features
│   ├── split.py                # Group-splitting helper
│   ├── train.py                # Logistic Regression training
│   ├── evaluate.py             # Holdout metrics
│   └── predict.py              # predict_candidate(resume_text, jd_text)
│
├── skills/
│   ├── skills_vocab.json
│   └── synonyms.json
│
├── data/
│   └── processed/              # Synthetic train/holdout pairs and features
│
├── models/                     # Saved model and vectoriser (joblib)
├── scripts/                    # Data generation, feature building, checks
└── docs/
    └── EXPERIMENT_LOG.md       # EDA snapshot; model metrics not yet recorded
```

---

## ⚙️ Setup

Python **3.11 or 3.12** is recommended.

```bash
git clone <your-repository-url>
cd SmartHire

python3 -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate

python -m pip install --upgrade pip
pip install -r requirements.txt
```

Verify the key dependencies:

```bash
python -c "import pandas, sklearn, sentence_transformers, streamlit; print('OK')"
```

> **Note:** the first run downloads the `all-MiniLM-L6-v2` embedding model (about 90 MB) from Hugging Face, so an internet connection is needed once. After that it runs fully offline.

---

## 🖥️ Run the app

```bash
streamlit run app.py
```

Open <http://localhost:8501>, paste the **resume text** and **job description**, then click **Analyze Candidate**.

The UI displays the score, predicted suitability, class probabilities, matched and mentioned skills, missing and contradicted requirements, experience and degree assessments, and the detailed requirement statuses.

---

## 🐍 Use `predict_candidate()`

```python
from src.predict import predict_candidate

result = predict_candidate(
    resume_text="""
    B.Tech Computer Science.
    5 years of Python and SQL experience.
    Built backend applications.
    """,
    jd_text="""
    Backend Engineer.
    Required: Python, SQL.
    At least 3 years of experience.
    Bachelor's degree required.
    """,
)
print(result)
```

The result includes `score`, `suitability`, `predicted_label`,
`top_class_probability`, `probabilities`, `matched_skills`,
`mentioned_skills`, `missing_mandatory`, `contradicted`,
`experience_assessment`, `degree_assessment`, and `requirements`.
It also includes `experience_years` and `degree_level`.

---

## 🎚️ Score and label definition

The model outputs class probabilities. The displayed score is:

```text
Score = 100 × ( P(Good Fit) + 0.5 × P(Potential Fit) )
```

| Label value | Suitability |
|---:|---|
| 0 | Poor Match |
| 1 | Potential Match |
| 2 | Good Match |

- The displayed score is a **ranking index** derived from class probabilities, not a probability of being hired.
- The Logistic Regression probabilities have **not been calibrated**.
- `suitability` is the predicted class; the score is calculated separately from the probabilities and does not use tuned score bands.

---

## 📊 Dataset

SmartHire currently uses a synthetically generated dataset.

| Item | Detail |
|---|---|
| Dataset type | Synthetic |
| Total pairs | 600 |
| Training pairs | 480 |
| Holdout pairs | 120 |
| Training job descriptions | 48 |
| Holdout job descriptions | 12 |
| Random seed | 42 |
| Split strategy | Grouped by job description |

Labels are generated using predefined candidate scenarios:
Poor Match, Potential Match and Good Match.

These labels are scenario-generated, not human-annotated.
The model's evaluation metrics therefore measure its ability
to reproduce the generated labels, not real-world hiring accuracy.

---

## 🧪 Experiments and results

No model evaluation metrics are recorded yet. The current
`docs/EXPERIMENT_LOG.md` contains an EDA snapshot from an earlier
dataset version (320 training rows and three job-description
templates), not model results for the current 600-pair dataset.

The current evaluator reports accuracy, balanced accuracy,
macro-F1, a classification report, and a confusion matrix on the
grouped holdout set. Results should be added here only after
running that evaluation on the current dataset.

---

## ✅ Testing and reliability

Run the focused matcher and requirement checks:

```bash
python -m scripts.test_stress_matching
python -m scripts.test_keyword_stuffing
python -m scripts.test_requirements
```

| Check | Expected behaviour |
|---|---|
| Skill mentioned without practical evidence | `Mentioned`, not `Met` |
| Explicitly negated skill | `Not mentioned` |
| Resume skill with practical evidence | `Met` |
| Insufficient stated experience | `Contradicted` |
| Empty resume | Requirements remain `Not mentioned` |

---

## 🗺️ Assignment coverage map

| Project area | Implementation |
|---|---|
| Synthetic data and grouped holdout | `scripts/generate_data.py` |
| Requirement extraction and matching | `src/requirements.py`, `src/matcher.py` |
| Feature extraction | `src/features.py` |
| Logistic Regression training | `src/train.py` |
| Holdout evaluation | `src/evaluate.py` |
| Prediction API | `predict_candidate(resume_text, jd_text)` in `src/predict.py` |
| Text-input interface | `app.py` |

---

## ⚠️ Assumptions and limitations

**Assumptions**

- Resume and job-description text are supplied as plain text.
- The JD states requirements in bullets or sentences that can be split.
- Generated dataset labels represent predefined scenarios, not recruiter judgement.

**Limitations**

- Labels are synthetic scenario labels, not human annotations or real hiring outcomes.
- Skill extraction depends on a predefined vocabulary and practical-evidence phrases.
- Semantic similarity is a model feature; it does not independently establish that a specific skill requirement is met.
- A skill *mentioned* is not proof of skill *proficiency*.
- Mandatory/preferred tagging relies on cue words and can miss unusual JD formats.
- The Streamlit interface accepts text only; PDF extraction and OCR are not implemented.
- Model probabilities have not been calibrated.
- No fairness audit across protected groups has been run.

---

## 🛡️ Responsible use

- Use as **decision support**, never as the sole basis to reject a candidate.
- No sensitive personal attributes (name, gender, age, photo, nationality) are used as features.
- Every result includes requirement statuses and probabilities; these outputs still require human interpretation.
- Do not commit real candidate resumes or personal data to this repository.

---

## 🤖 AI usage disclosure

> **Edit this section to reflect exactly what you did. It must be honest.**

AI assistance was used during development. Update this disclosure to accurately describe the tools used and contributions before publishing.

---

## 🔁 Reproducibility

- **Random seed:** `42` in the synthetic data generator.
- **Library versions** are pinned in `requirements.txt`.
- **Reproduce everything from scratch:**

```bash
python -m scripts.generate_data
python -m scripts.build_features
python -m src.train
python -m scripts.build_holdout_features
python -m src.evaluate
python -m scripts.test_stress_matching
streamlit run app.py
```

- Feature building fits TF-IDF on training text and reuses that vectorizer for the holdout set.
- Training and feature-building steps generate the model and vectorizer artifacts required by `predict_candidate()`.
- The embedding model is downloaded once from Hugging Face and then cached.

---

<div align="center">

**Author:** `<Your Name>` · `<email>` · `<GitHub profile>`

Built for the CampusPe AI/ML Internship Technical Assignment, November 2026.

</div>