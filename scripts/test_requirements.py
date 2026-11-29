from src.requirements import extract_requirements

job_description = """
Python experience is required.
Docker knowledge is preferred.
AWS experience would be a plus.
Java experience is not required.
SQL skills are essential.
"""

requirements = extract_requirements(job_description)

for requirement in requirements:
    print(requirement)

advantage_requirements = extract_requirements("AWS knowledge is an advantage.")
beneficial_requirements = extract_requirements("Docker experience is beneficial.")
useful_requirements = extract_requirements("AWS and Redis knowledge is useful.")

assert advantage_requirements[0]["importance"] == "preferred"
assert beneficial_requirements[0]["importance"] == "preferred"
assert all(item["importance"] == "preferred" for item in useful_requirements)
