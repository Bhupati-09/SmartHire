
from src.requirements import extract_requirements
from src.matcher import match_requirements


job_description = """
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

requirements = extract_requirements(job_description)

results = match_requirements(resume, requirements)

for result in results:
    print(result)
