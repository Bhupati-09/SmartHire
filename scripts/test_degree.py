
from src.extractors import extract_degree

test_cases = [
    "Diploma in Computer Science",
    "B.Tech in Information Technology",
    "Bachelor's degree in Mathematics",
    "BSc in Physics",
    "M.Tech in Artificial Intelligence",
    "MBA in Business Analytics",
    "PhD in Machine Learning",
    "Doctorate in Computer Science",
    "Completed B.Tech and MBA",
    "Python developer with SQL skills"
]

for text in test_cases:
    result = extract_degree(text)

    print(f"Input: {text}")
    print(f"Degree level: {result}")
    print("-" * 40)
