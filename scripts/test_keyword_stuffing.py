
from src.requirements import extract_requirements
from src.matcher import has_practical_evidence, match_requirements

job_description = """
Python developer required.
SQL is mandatory.
Docker is required.
"""

normal_resume = """
I am a Python developer with experience building backend applications.
"""

stuffed_resume = """
I am a Python developer with experience building backend applications.
I have heard of SQL, Docker, Kubernetes, React, AWS, Java,
Machine Learning, MongoDB, Spark, and Redis.
"""

requirements = extract_requirements(job_description)

normal_results = match_requirements(normal_resume, requirements)
stuffed_results = match_requirements(stuffed_resume, requirements)

normal_skill_statuses = {
    result["requirement"]: result["status"]
    for result in normal_results
}
assert normal_skill_statuses["python"] == "Met"

for phrase in (
    "Python developer",
    "proficient in Python",
    "skilled in Python",
    "expertise in Python",
):
    assert has_practical_evidence(phrase, "python")

print("NORMAL RESUME:")
for result in normal_results:
    print(result)

print("\nKEYWORD-STUFFED RESUME:")
for result in stuffed_results:
    print(result)


negative_resume = """
I have experience with Python.
I have no experience with SQL.
I have never worked with Docker.
"""

negative_results = match_requirements(negative_resume, requirements)

print("\nNEGATIVE-CONTEXT RESUME:")
for result in negative_results:
    print(result)

negative_skill_statuses = {
    result["requirement"]: result["status"]
    for result in negative_results
}
assert negative_skill_statuses["python"] == "Met"
assert negative_skill_statuses["sql"] == "Not mentioned"
assert negative_skill_statuses["docker"] == "Not mentioned"

awareness_resume = """
I have experience with Python.
I have heard of SQL and Docker, but have never used them.
"""

awareness_results = match_requirements(
    awareness_resume,
    requirements
)

print("\nAWARENESS-ONLY RESUME:")
for result in awareness_results:
    print(result)

awareness_skill_statuses = {
    result["requirement"]: result["status"]
    for result in awareness_results
}
assert awareness_skill_statuses["python"] == "Met"
assert awareness_skill_statuses["sql"] == "Not mentioned"
assert awareness_skill_statuses["docker"] == "Not mentioned"
assert all(
    result["status"] == "Mentioned"
    for result in stuffed_results
    if result["requirement"] in {"sql", "docker"}
)