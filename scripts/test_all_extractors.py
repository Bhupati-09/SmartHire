from src.extractors import (
    extract_skills,
    extract_years,
    extract_degree,
)

test_cases = [
    "Python developer with 5 years experience and B.Tech degree.",
    "JavaScript developer with 3+ years experience and MBA.",
    "Fresh graduate with no experience, BSc in Physics.",
    "Machine Learning engineer with 6-month internship.",
    "AWS and Docker specialist with 2 yrs experience.",
    "PhD in Computer Science with Python skills.",
    "Diploma in IT with no experience.",
    "Worked from 2019 to 2022 using SQL and Python.",
    "Experienced developer with MBA and 7 years experience.",
    "Python developer with SQL skills."
]

for i, text in enumerate(test_cases, 1):
    print(f"\nTEST CASE {i}")
    print("Input:", text)

    print("Skills:", extract_skills(text))
    print("Experience:", extract_years(text))
    print("Degree:", extract_degree(text))

    print("-" * 50)
