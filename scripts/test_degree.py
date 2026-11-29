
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
    "Python developer with SQL skills",
    " AWS experience would be a plus.",
    "Python developer should be able to work independently.",
    "B.E. in Mechanical Engineering",
]

expected_regressions = {
    test_cases[-3]: None,
    test_cases[-2]: None,
    test_cases[-1]: 2,
}

for text in test_cases:
    result = extract_degree(text)

    print(f"Input: {text}")
    print(f"Degree level: {result}")
    print("-" * 40)

    if text in expected_regressions:
        expected = expected_regressions[text]
        assert result == expected, f"Expected {expected!r}, got {result!r} for {text!r}"
