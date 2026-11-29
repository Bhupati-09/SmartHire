
from src.requirements import extract_requirements
from src.matcher import match_requirements
from src.features import extract_features

from src.similarity import fit_tfidf

jd = """
Python and SQL are required.
At least 5 years of experience is required.
Bachelor's degree is essential.
AWS knowledge is preferred.
"""

resume = """
Python developer with SQL skills.
2 years of experience.
Diploma in Computer Science.
"""

training_documents = [
    resume,
    jd,
    "Java developer with Spring Boot experience",
    "Data scientist with statistics and pandas skills",
]
tfidf_vectorizer = fit_tfidf(training_documents)

requirements = extract_requirements(jd)

matches = match_requirements(resume, requirements)

features = extract_features(
    resume,
    jd,
    matches,
    tfidf_vectorizer,
)

print("Matching results:")
for match in matches:
    print(match)

print("\nExtracted features:")
for name, value in features.items():
    print(f"{name}: {value}")


print("\nMissing information test:")

fresh_resume = """
Fresh graduate with no experience.
Python developer with SQL skills.
"""

fresh_matches = match_requirements(fresh_resume, requirements)

fresh_features = extract_features(
    fresh_resume,
    jd,
    fresh_matches,
    tfidf_vectorizer,
)

for name, value in fresh_features.items():
    print(f"{name}: {value}")