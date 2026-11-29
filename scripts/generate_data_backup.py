import random
import pandas as pd

ROLES = {
    "Data Scientist": {
        "core": ["python", "sql", "machine learning", "pandas", "statistics"],
        "bonus": ["pytorch", "aws", "spark", "docker"],
        "min_exp": 3
    },
    "Frontend Developer": {
        "core": ["javascript", "react", "html", "css", "typescript"],
        "bonus": ["next.js", "tailwind", "graphql", "git"],
        "min_exp": 2
    },
    "Backend Engineer": {
        "core": ["python", "java", "sql", "rest api", "docker"],
        "bonus": ["kubernetes", "redis", "aws", "microservices"],
        "min_exp": 3
    }
}

EDUCATIONS = ["High School", "Bachelors", "Masters", "PhD"]

def create_dataset(num_samples=400):
    rows = []
    role_names = list(ROLES.keys())

    for i in range(num_samples):
        target_role = random.choice(role_names)
        job_spec = ROLES[target_role]
        
        # Decide scenario type to ensure balanced classes
        scenario = random.choice(["strong", "partial", "mismatch"])
        
        if scenario == "strong":
            cand_skills = random.sample(job_spec["core"], k=4) + random.sample(job_spec["bonus"], k=2)
            cand_exp = random.randint(job_spec["min_exp"], job_spec["min_exp"] + 5)
            cand_edu = random.choice(["Bachelors", "Masters", "PhD"])
            score = random.randint(75, 98)
            label = 2
        elif scenario == "partial":
            other_role = random.choice([r for r in role_names if r != target_role])
            cand_skills = random.sample(job_spec["core"], k=2) + random.sample(ROLES[other_role]["core"], k=2)
            cand_exp = max(0, job_spec["min_exp"] - 1)
            cand_edu = random.choice(["Bachelors", "Masters"])
            score = random.randint(45, 68)
            label = 1
        else:
            other_role = random.choice([r for r in role_names if r != target_role])
            cand_skills = random.sample(ROLES[other_role]["core"], k=3)
            cand_exp = random.randint(0, 2)
            cand_edu = random.choice(["High School", "Bachelors"])
            score = random.randint(10, 35)
            label = 0

        job_desc = f"Looking for a {target_role} with {job_spec['min_exp']}+ years experience in {', '.join(job_spec['core'])}."
        resume_text = f"{cand_edu} graduate with {cand_exp} years experience. Skilled in {', '.join(cand_skills)}."

        rows.append({
            "pair_id": f"PAIR_{i:04d}",
            "role": target_role,
            "job_description": job_desc,
            "resume_text": resume_text,
            "years_exp": cand_exp,
            "education": cand_edu,
            "match_score": score,
            "label": label
        })

    df = pd.DataFrame(rows)
    
    # Split 80% Train, 20% Holdout Test
    holdout = df.sample(frac=0.2, random_state=42)
    train = df.drop(holdout.index)
    
    train.to_csv("data/processed/train_pairs.csv", index=False)
    holdout.to_csv("data/processed/holdout_test.csv", index=False)
    print(f"Saved {len(train)} training pairs and {len(holdout)} holdout pairs.")

if __name__ == "__main__":
    create_dataset(400)