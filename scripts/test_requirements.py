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
