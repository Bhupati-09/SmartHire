import random
from pathlib import Path

import pandas as pd


RANDOM_SEED = 42

ROLES = {
    "Data Scientist": {
        "core": ["python", "sql", "machine learning", "pandas", "statistics"],
        "bonus": ["pytorch", "aws", "spark", "docker"],
        "min_exp": 3,
    },
    "Frontend Developer": {
        "core": ["javascript", "react", "html", "css", "typescript"],
        "bonus": ["next.js", "tailwind", "graphql", "git"],
        "min_exp": 2,
    },
    "Backend Engineer": {
        "core": ["python", "java", "sql", "rest api", "docker"],
        "bonus": ["kubernetes", "redis", "aws", "microservices"],
        "min_exp": 3,
    },
}

EDUCATIONS = ["High School", "Bachelors", "Masters", "PhD"]

JD_TEMPLATES = [
    "We are hiring a {role} to work on projects involving {required}. "
    "The candidate should have {experience}+ years of experience. "
    "Knowledge of {preferred} is an advantage. A Bachelor's degree is required.",

    "Our team needs a {role} with skills in {required}. "
    "Applicants must bring at least {experience} years of experience. "
    "Familiarity with {preferred} is preferred. A Bachelor's degree is required.",

    "Looking for a {role} experienced in {required}. "
    "This position requires {experience}+ years of professional experience. "
    "Additional knowledge of {preferred} would be useful. A Bachelor's degree is required.",

    "The ideal {role} will demonstrate practical ability in {required}. "
    "Candidates need {experience} or more years of experience. "
    "Experience with {preferred} is a plus. A Bachelor's degree is required.",
]

PROJECT_EXAMPLES = [
    "built practical projects",
    "worked on team assignments",
    "developed production-style applications",
    "contributed to technical projects",
]


def create_job_descriptions(rng):
    """Create 20 different job descriptions for each role."""
    job_descriptions = []

    for role, spec in ROLES.items():
        for variation in range(20):
            required = rng.sample(
                spec["core"],
                k=rng.randint(3, len(spec["core"]))
            )

            preferred = rng.sample(
                spec["bonus"],
                k=rng.randint(1, 3)
            )

            experience = spec["min_exp"] + rng.randint(0, 3)
            template = JD_TEMPLATES[variation % len(JD_TEMPLATES)]

            jd_text = template.format(
                role=role,
                required=", ".join(required),
                experience=experience,
                preferred=", ".join(preferred),
            )

            job_descriptions.append({
                "jd_id": f"JD_{len(job_descriptions):04d}",
                "role": role,
                "job_description": jd_text,
                "required_skills": required,
                "preferred_skills": preferred,
                "required_experience": experience,
            })

    return job_descriptions


def create_resume(jd, scenario, candidate_number, rng):
    """Create one synthetic candidate resume for a job description."""
    role = jd["role"]
    required = jd["required_skills"]
    preferred = jd["preferred_skills"]

    other_roles = [name for name in ROLES if name != role]
    other_role = rng.choice(other_roles)
    other_skills = ROLES[other_role]["core"]

    if scenario == "strong":
        skills = required + rng.sample(
            preferred,
            k=min(2, len(preferred))
        )
        years = rng.randint(
            jd["required_experience"],
            jd["required_experience"] + 5
        )
        education = rng.choice(["Bachelors", "Masters", "PhD"])
        score = rng.randint(75, 98)
        label = 2

    elif scenario == "partial":
        matched_count = max(1, len(required) // 2)
        skills = rng.sample(required, k=matched_count)
        skills += rng.sample(other_skills, k=2)
        years = max(0, jd["required_experience"] - 1)
        education = rng.choice(["Bachelors", "Masters"])
        score = rng.randint(45, 68)
        label = 1

    else:
        skills = rng.sample(other_skills, k=4)
        years = rng.randint(0, 2)
        education = rng.choice(["High School", "Bachelors"])
        score = rng.randint(10, 35)
        label = 0

    skills = list(dict.fromkeys(skills))
    project = rng.choice(PROJECT_EXAMPLES)

    resume_text = (
        f"{education} graduate with {years} years of experience. "
        f"Skilled in {', '.join(skills)}. "
        f"Has {project}."
    )

    return {
        "pair_id": f"PAIR_{jd['jd_id']}_{candidate_number:02d}",
        "resume_id": f"RES_{jd['jd_id']}_{candidate_number:02d}",
        "jd_id": jd["jd_id"],
        "role": role,
        "job_description": jd["job_description"],
        "resume_text": resume_text,
        "years_exp": years,
        "education": education,
        "match_score": score,
        "label": label,
    }


def create_dataset(num_samples=None):
    rng = random.Random(RANDOM_SEED)

    job_descriptions = create_job_descriptions(rng)

    if num_samples is not None and num_samples != len(job_descriptions) * 10:
        raise ValueError(
            "This generator creates exactly 10 candidates per JD "
            f"({len(job_descriptions) * 10} pairs)."
        )

    rows = []

    for jd in job_descriptions:
        # Keep all three label types represented for every JD.
        scenarios = (
            ["strong"] * 4
            + ["partial"] * 3
            + ["mismatch"] * 3
        )
        rng.shuffle(scenarios)

        for candidate_number, scenario in enumerate(scenarios, start=1):
            rows.append(
                create_resume(jd, scenario, candidate_number, rng)
            )

    df = pd.DataFrame(rows)

    # Split by unique job description, not by individual rows.
    all_jd_ids = [jd["jd_id"] for jd in job_descriptions]
    holdout_jd_ids = set(rng.sample(all_jd_ids, k=12))

    holdout = df[df["jd_id"].isin(holdout_jd_ids)].copy()
    train = df[~df["jd_id"].isin(holdout_jd_ids)].copy()

    output_dir = Path("data/processed")
    output_dir.mkdir(parents=True, exist_ok=True)

    train.to_csv(output_dir / "train_pairs.csv", index=False)
    holdout.to_csv(output_dir / "holdout_test.csv", index=False)

    print(f"Total pairs: {len(df)}")
    print(f"Training pairs: {len(train)}")
    print(f"Holdout pairs: {len(holdout)}")
    print(f"Training JDs: {train['jd_id'].nunique()}")
    print(f"Holdout JDs: {holdout['jd_id'].nunique()}")


if __name__ == "__main__":
    create_dataset(600)
