from src.extractors import extract_years

test_cases = [
    "I have 5 years of Python experience.",
    "Worked as a developer for 3+ years.",
    "Software engineer from 2019 to 2022.",
    "Completed a 6-month internship.",
    "Worked for 2 yrs in data science.",
    "Fresh graduate with no experience.",
    "Python developer with SQL skills."
]

for text in test_cases:
    result = extract_years(text)
    print(f"Input: {text}")
    print(f"Experience: {result}")
    print("-" * 40)
