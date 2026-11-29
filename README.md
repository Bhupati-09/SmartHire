<div align="center">

# 🎯 SmartHire

### Explainable Resume–Job Suitability Evaluation

*Every job requirement is checked against the resume as **Met**, **Not mentioned** or **Contradicted**, and an ML model turns that checklist into a calibrated suitability score.*

![Python](https://img.shields.io/badge/Python-3.11%20%7C%203.12-3776AB?logo=python&logoColor=white)
![scikit-learn](https://img.shields.io/badge/scikit--learn-ML-F7931E?logo=scikitlearn&logoColor=white)
![LightGBM](https://img.shields.io/badge/LightGBM-Classifier-2E8B57)
![Streamlit](https://img.shields.io/badge/Streamlit-UI-FF4B4B?logo=streamlit&logoColor=white)
![Status](https://img.shields.io/badge/Status-Prototype-blue)
![Use](https://img.shields.io/badge/Use-Decision%20Support%20Only-orange)

**Built for the CampusPe AI/ML Internship Technical Assignment**

</div>

---

> [!IMPORTANT]
> SmartHire is a **decision-support prototype**, not an automated hiring decision-maker. The score is a ranking index, **not a probability of being hired**. A qualified human must review every result.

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
- [Use `predict()`](#-use-predict)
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
| **Missing ≠ mismatch** | "No degree mentioned" is treated the same as "has no degree" | Unknown values are stored as `None`, never `0`, and every requirement gets one of three statuses |
| **Models that ignore the JD** | A model can rate an unrelated resume as a good fit | Every feature is built *from the JD's requirements*, so the model cannot ignore it |
| **Leaky evaluation** | The same resume or JD appears in both train and test, inflating scores | Group split by job description, with shared resumes removed from training |

---

## ✨ Key features

- **Requirement checklist:** splits the JD into individual requirements and tags each as *mandatory* or *preferred*.
- **Three-state judgement:** `Met`, `Not mentioned` or `Contradicted`, with the supporting resume sentence as evidence.
- **Unseen-skill handling:** sentence embeddings match meaning, so "built REST APIs in Flask" can satisfy "backend API development" without shared keywords.
- **Structured extraction:** skills (with synonyms), years of experience, and degree level.
- **Learned score:** a classifier over ~20 checklist features, not hand-written rules.
- **Explainability:** per-feature contributions plus a plain-English explanation.
- **Fresher-aware:** tested on a hand-made set with projects, CGPA and internships, not only experienced tech profiles.
- **Robust input handling:** clear errors for empty, garbled or unreadable input, with no crashes.
- **Free and local:** no paid API and no external LLM calls.

---

## 🏗️ System architecture

```mermaid
flowchart LR
    subgraph IN["📥 INPUT"]
        R["📄 Resume<br/>PDF upload or text"]
        J["📋 Job description<br/>text"]
    end

    subgraph PRE["🧹 PREPROCESSING"]
        P1["pypdf extraction<br/>and validation"]
        P2["cleaning.py<br/>fix glued words, normalise"]
    end

    subgraph EXT["🔎 EXTRACTION"]
        E1["extractors.py<br/>skills, years, degree"]
        E2["requirements.py<br/>split JD, tag mandatory<br/>or preferred"]
    end

    subgraph MATCH["⚖️ REQUIREMENT CHECKLIST"]
        M1["matcher.py<br/>embedding similarity<br/>plus numeric checks"]
        M2{{"Status per requirement"}}
        S1["✅ Met"]
        S2["❔ Not mentioned"]
        S3["❌ Contradicted"]
    end

    subgraph ML["🧠 MACHINE LEARNING"]
        F["features.py<br/>about 20 features per pair"]
        C["LightGBM classifier<br/>calibrated"]
        SC["Score 0-100<br/>and suitability band"]
    end

    subgraph OUT["📤 OUTPUT"]
        PR["predict.py<br/>JSON-serialisable dict"]
        UI["🖥️ Streamlit app.py"]
    end

    R --> P1 --> P2
    J --> P2
    P2 --> E1
    P2 --> E2
    E1 --> M1
    E2 --> M1
    M1 --> M2
    M2 --> S1 & S2 & S3
    S1 & S2 & S3 --> F
    E1 --> F
    F --> C --> SC --> PR --> UI
    C -. "pred_contrib" .-> PR

    classDef input fill:#E3F2FD,stroke:#1976D2,color:#0D47A1
    classDef proc fill:#F3E5F5,stroke:#8E24AA,color:#4A148C
    classDef match fill:#FFF8E1,stroke:#F9A825,color:#5D4037
    classDef ml fill:#E8F5E9,stroke:#2E7D32,color:#1B5E20
    classDef out fill:#FFEBEE,stroke:#C62828,color:#B71C1C
    class R,J input
    class P1,P2,E1,E2 proc
    class M1,M2,S1,S2,S3 match
    class F,C,SC ml
    class PR,UI out
```

### Module responsibilities

| Module | Responsibility |
|---|---|
| `src/data_loader.py` | Loads the dataset, counts unique resumes and JDs, flags duplicates and conflicting labels |
| `src/cleaning.py` | Text cleaning, including glued-word repair |
| `src/extractors.py` | Skills (vocabulary and synonyms), years of experience, degree level |
| `src/requirements.py` | JD → list of requirements, each tagged mandatory or preferred |
| `src/matcher.py` | Requirement ↔ resume evidence, status assignment |
| `src/similarity.py` | TF-IDF similarity (vectoriser fit on training data only) |
| `src/semantic_similarity.py` | Sentence embeddings with a cache so each text is embedded once |
| `src/features.py` | Checklist → numeric feature vector |
| `src/split.py` | Group split by JD, leakage-safe |
| `src/train.py` | Baselines, three models, grouped CV, calibration, saving artifacts |
| `src/evaluate.py` | Metrics, per-group performance, train/test gap |
| `src/predict.py` | Public `predict(resume, job_description)` |
| `app.py` | Streamlit UI that calls only `predict()` |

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

    B -- "No (skill or duty)" --> E["Find best matching<br/>resume sentence"]
    E --> F{"Similarity ≥<br/>tuned threshold?"}
    F -- Yes --> MET
    F -- No --> NM

    classDef met fill:#E8F5E9,stroke:#2E7D32,color:#1B5E20
    classDef nm fill:#FFF8E1,stroke:#F9A825,color:#5D4037
    classDef con fill:#FFEBEE,stroke:#C62828,color:#B71C1C
    class MET met
    class NM nm
    class CON con
```

| Example | Status | Why |
|---|---|---|
| JD wants 5 years, resume says 2 years | ❌ Contradicted | A stated value fails the requirement |
| JD wants 5 years, resume gives no dates | ❔ Not mentioned | Unknown, so it must not be treated as a failure |
| JD wants "backend API experience", resume says "built REST APIs in Flask" | ✅ Met | Semantic match found, with the sentence shown as evidence |
| JD wants "Kubernetes", resume never mentions containers | ❔ Not mentioned | No evidence either way |

The "Met" similarity threshold is **tuned on validation data**, not guessed.

---

## 🔬 Training pipeline

```mermaid
flowchart LR
    D1[("🤗 Hugging Face<br/>resume-job-description-fit")] --> D2["data_loader.py<br/>audit and DATA_CARD"]
    D2 --> D3["split.py<br/>group split by JD<br/>~20% JDs held out"]
    D3 --> D4["Drop train pairs that<br/>share a resume or JD<br/>with the test set"]
    D4 --> D5["features.py<br/>TF-IDF fit on train only"]
    D5 --> D6["Baselines<br/>majority class<br/>TF-IDF thresholds"]
    D5 --> D7["Models<br/>Logistic Regression<br/>Random Forest<br/>LightGBM"]
    D7 --> D8["Grouped CV<br/>train only"]
    D8 --> D9["Calibrate the winner"]
    D9 --> D10["evaluate.py<br/>stress tests<br/>error analysis"]
    D9 --> D11[("💾 models/<br/>joblib artifacts")]

    classDef data fill:#E3F2FD,stroke:#1976D2,color:#0D47A1
    classDef step fill:#F3E5F5,stroke:#8E24AA,color:#4A148C
    classDef final fill:#E8F5E9,stroke:#2E7D32,color:#1B5E20
    class D1,D11 data
    class D2,D3,D4,D5,D6,D7,D8 step
    class D9,D10 final
```

---

## 🧰 Technology stack

| Category | Technology | Purpose |
|---|---|---|
| Language | Python 3.11 / 3.12 | Core implementation |
| Data | pandas, NumPy, `datasets` | Loading and manipulation |
| Classical NLP | Regex, TF-IDF (scikit-learn) | Cleaning, extraction, lexical similarity |
| Semantic NLP | `sentence-transformers` (`all-MiniLM-L6-v2`) | Free, local embeddings for unseen skills |
| ML | scikit-learn, LightGBM | Baselines, Logistic Regression, Random Forest, LightGBM |
| PDF | pypdf | Resume text extraction |
| UI | Streamlit | Basic interface |
| Persistence | joblib | Model and vectoriser artifacts |
| Visualisation | matplotlib, seaborn | EDA and evaluation plots |
| Testing | pytest | Stress and unit tests |

> No paid API is required anywhere in this project.

---

## 📁 Repository layout

```text
SmartHire/
├── app.py                      # Streamlit UI (calls predict() only)
├── requirements.txt
├── README.md
│
├── src/
│   ├── data_loader.py          # Load and audit dataset
│   ├── cleaning.py             # Text cleaning
│   ├── extractors.py           # Skills, years, degree
│   ├── requirements.py         # JD -> requirement list
│   ├── matcher.py              # Requirement <-> resume evidence
│   ├── similarity.py           # TF-IDF similarity
│   ├── semantic_similarity.py  # Embeddings and cache
│   ├── features.py             # Checklist -> features
│   ├── split.py                # Leakage-safe group split
│   ├── train.py                # Training, CV, calibration
│   ├── evaluate.py             # Metrics and analysis
│   └── predict.py              # predict(resume, job_description)
│
├── skills/
│   ├── skills_vocab.json       # ~300-skill vocabulary
│   └── synonyms.json           # e.g. "JS" -> "javascript"
│
├── data/
│   ├── raw/
│   ├── processed/
│   └── handmade_test.csv       # Hand-curated fresher / non-tech pairs
│
├── models/                     # Saved model and vectoriser (joblib)
├── notebooks/
│   ├── 01_eda.ipynb
│   ├── 02_experiments.ipynb
│   └── 03_error_analysis.ipynb
├── tests/
│   └── stress_tests.py
└── docs/
    ├── DATA_CARD.md            # Sources, labels, biases, limitations
    ├── EXPERIMENT_LOG.md       # Every run: tried / result / decision
    └── CRITICAL_THINKING.md    # Answers to the six assignment questions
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

Verify the install:

```bash
python -c "import lightgbm, sentence_transformers, streamlit; print('OK')"
```

> **Note:** the first run downloads the `all-MiniLM-L6-v2` embedding model (about 90 MB) from Hugging Face, so an internet connection is needed once. After that it runs fully offline.

---

## 🖥️ Run the app

```bash
streamlit run app.py
```

Open <http://localhost:8501>, then either **upload a PDF** or **paste resume text**, paste the **job description**, and click **Analyze Candidate**.

The UI displays: score, suitability, matched skills, missing mandatory requirements, contradicted requirements, experience assessment, qualification assessment, not-mentioned items, and the explanation.

---

## 🐍 Use `predict()`

```python
import json
from src.predict import predict

result = predict(
    resume="B.Tech CSE. Built REST APIs in Flask. 2 years Python and SQL experience.",
    job_description="Backend Developer. Required: Python, SQL, 3+ years experience. Preferred: Docker.",
)
print(json.dumps(result, indent=2))
```

Returned keys:

| Key | Type | Meaning |
|---|---|---|
| `matching_score` | float (0–100) | Ranking index. See [Score and label definition](#-score-and-label-definition) |
| `suitability` | str | `Suitable`, `Partially Suitable` or `Unsuitable` |
| `matched_skills` | list | Requirements marked **Met**, with evidence |
| `missing_mandatory_requirements` | list | Mandatory requirements marked **Not mentioned** |
| `contradicted_requirements` | list | Requirements that the resume **explicitly fails** (kept separate) |
| `experience_assessment` | dict | `status` (`met` / `contradicted` / `unknown`) and `evidence` |
| `qualification_assessment` | dict | Same structure for degree level |
| `uncertain_or_unmentioned` | list | Everything the resume says nothing about |
| `explanation` | str | Plain-English reasoning from top feature contributions |
| `confidence` | str | `low` flag when the top class probability is weak |
| `model_version` | str | Artifact version for traceability |

Empty, garbage or unreadable input returns a clear error entry. It never raises an unhandled exception.

---

## 🎚️ Score and label definition

The model outputs class probabilities. The displayed score is:

```text
Score = 100 × ( P(Good Fit) + 0.5 × P(Potential Fit) )
```

| Dataset label | Assignment label | Score band (tuned on validation) |
|---|---|---|
| No Fit | Unsuitable | `< TBD` |
| Potential Fit | Partially Suitable | `TBD – TBD` |
| Good Fit | Suitable | `≥ TBD` |

- Bands are tuned on **validation data**, so the score and label can never contradict each other.
- The score is a **ranking index**. It is described as a probability only if calibration (see `docs/EXPERIMENT_LOG.md`) supports it, and even then not as the probability of being hired.
- A **low-confidence flag** is raised when the top class probability is weak.

---

## 📊 Dataset

| Item | Detail |
|---|---|
| Primary source | Hugging Face `cnamuangtoun/resume-job-description-fit` |
| Labels | No Fit / Potential Fit / Good Fit |
| Size | About 8,000 pairs from **642 unique resumes and 280 unique JDs** (verified in `data_loader.py`, see `docs/DATA_CARD.md`) |
| Licence | `TBD: confirm on the dataset page and record in DATA_CARD.md` |
| Additional test data | `data/handmade_test.csv`: hand-curated pairs covering fresher resumes (projects, CGPA, internships) and non-tech roles |

### Known issues, and what was done about them

1. **Hidden leakage.** Pairs share a small pool of resumes and JDs, so a random split puts the same resume in train and test. → *Group split by JD, with shared resumes removed from training.*
2. **Noisy labels.** Published re-annotation of a sample shows weak agreement with the original labels, and Good vs Potential depends heavily on the job. → *Treated as weak supervision. Reported on a hand-labelled set separately.*
3. **JD-blind models.** Models fine-tuned on this data can rate unrelated resumes highly. → *Requirement-based features plus an unrelated-JD stress test.*
4. **Population bias.** The data is mostly experienced tech professionals. → *Hand-made fresher and non-tech evaluation set.*

Full details of sources, labels, assumptions, limitations and biases are in [`docs/DATA_CARD.md`](docs/DATA_CARD.md).

---

## 🧪 Experiments and results

> Fill this table from `docs/EXPERIMENT_LOG.md` after training. **Do not report numbers you have not run.**

| # | Model | Split | Macro-F1 | Per-class recall (No / Potential / Good) | Notes |
|---|---|---|---:|---|---|
| B1 | Majority class (baseline) | Group | — | — | Lower bound |
| B2 | TF-IDF similarity + thresholds (baseline) | Group | — | — | Similarity baseline, not a learned classifier |
| 1 | Logistic Regression | Group | — | — | |
| 2 | Random Forest | Group | — | — | |
| 3 | LightGBM | Group | — | — | |
| ★ | Selected model (calibrated) | Group | — | — | Chosen on validation, not test |
| ⚠ | Same model, **random** split | Random | — | — | Shows how much leakage inflates the score |

**Metrics reported:** macro-F1, per-class precision and recall, confusion matrix, class distribution, calibration, and train-vs-test gap. Accuracy is supplementary only.

**Key experiment:** the same model under a random split vs a group split. The drop between them is the evidence for the "98% accuracy" critical-thinking question.

Further results:

- Per job-category performance (data/ML, web, non-tech): `TBD`
- Performance on `handmade_test.csv` (fresher / unfamiliar profiles): `TBD`
- At least five dissected error cases (feature values, checklist, root cause): [`notebooks/03_error_analysis.ipynb`](notebooks/03_error_analysis.ipynb)

---

## ✅ Testing and reliability

Run the stress tests:

```bash
python -m pytest tests/stress_tests.py -v
```

| Stress test | Expected behaviour |
|---|---|
| Keyword-stuffed resume | Must **not** score high |
| Synonyms swapped (`JS` ↔ `javascript`) | Score roughly unchanged |
| Required skill deleted | Score drops |
| Unrelated JD | `Unsuitable` |
| Empty or garbage resume | Handled without crashing |
| Same input twice | Identical output (determinism) |
| `json.dumps(predict(...))` on varied inputs | Always succeeds |

Any failing test is documented with its root cause in `docs/EXPERIMENT_LOG.md`.

---

## 🗺️ Assignment coverage map

| CampusPe requirement | Where it is addressed |
|---|---|
| A. Dataset research, provenance, biases | `docs/DATA_CARD.md`, `src/data_loader.py`, `data/handmade_test.csv` |
| B. EDA, five findings with plots | `notebooks/01_eda.ipynb` |
| C. Preprocessing and feature engineering, no leakage | `src/cleaning.py`, `src/extractors.py`, `src/features.py`, `src/split.py` |
| D. Baseline plus three models, validation, tuning | `src/train.py`, `notebooks/02_experiments.ipynb`, `docs/EXPERIMENT_LOG.md` |
| E. Metrics beyond accuracy, error analysis | `src/evaluate.py`, `notebooks/03_error_analysis.ipynb` |
| `predict(resume, job_description)` | `src/predict.py` |
| Basic UI with PDF upload | `app.py` |
| Missing vs confirmed mismatch | `src/matcher.py`, [How a requirement is judged](#-how-a-requirement-is-judged) |
| Six critical-thinking answers | `docs/CRITICAL_THINKING.md` |
| Reproducibility and README | This file, pinned `requirements.txt`, fixed seeds |

---

## ⚠️ Assumptions and limitations

**Assumptions**

- Resume text is in English and extractable (not a scanned image).
- The JD states requirements in bullets or sentences that can be split.
- Dataset labels are a noisy proxy for recruiter judgement.

**Limitations**

- Labels come from a public dataset with weak inter-annotator agreement, so scores reflect that data, not real hiring outcomes.
- Skill extraction depends on a predefined vocabulary. Embeddings help with unseen skills but are not perfect.
- A skill *mentioned* is not proof of skill *proficiency*.
- Mandatory/preferred tagging relies on cue words and section headers, and can miss unusual JD formats.
- Scanned-image PDFs are not supported (no OCR).
- Probabilities are only as calibrated as `docs/EXPERIMENT_LOG.md` shows.
- No fairness audit across protected groups has been run. See the limitations section of `docs/CRITICAL_THINKING.md` for planned work.

---

## 🛡️ Responsible use

- Use as **decision support**, never as the sole basis to reject a candidate.
- No sensitive personal attributes (name, gender, age, photo, nationality) are used as features.
- Every result exposes its **evidence**, and uncertainty is shown rather than hidden.
- Do not commit real candidate resumes or personal data to this repository.

---

## 🤖 AI usage disclosure

> **Edit this section to reflect exactly what you did. It must be honest.**

AI assistance (Claude) was used for [planning the project, explaining concepts, generating boilerplate such as the repository skeleton, plotting helpers and the Streamlit layout, and reviewing drafts]. The author wrote and ran [the extractors, requirement matching, feature builder, training and evaluation code, and `predict()`], reviewed all generated code, and validated results independently. All experiment numbers in this README come from runs recorded in `docs/EXPERIMENT_LOG.md`.

---

## 🔁 Reproducibility

- **Random seeds** are fixed in a single config and recorded in the experiment log.
- **Library versions** are pinned in `requirements.txt`.
- **Reproduce everything from scratch:**

```bash
python -m src.data_loader      # download and audit data
python -m src.train            # split, train, calibrate, save to models/
python -m src.evaluate         # metrics and error-analysis tables
python -m pytest tests/stress_tests.py -v
streamlit run app.py
```

- If model files are not committed, `python -m src.train` regenerates them.
- The embedding model is downloaded once from Hugging Face and then cached.

---

<div align="center">

**Author:** `<Your Name>` · `<email>` · `<GitHub profile>`

Built for the CampusPe AI/ML Internship Technical Assignment, November 2026.

</div>