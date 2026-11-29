from src.requirements import extract_requirements
from src.matcher import match_requirements


jd = """
Python is required.
SQL is required.
Docker is preferred.
At least 5 years experience is required.
Bachelor's degree is required.
"""

requirements = extract_requirements(jd)


def test_strong_resume():
    resume = """
    Bachelor's graduate with 7 years experience.
    Used Python, used SQL, and worked with Docker.
    """

    results = match_requirements(resume, requirements)

    assert all(
        item["status"] == "Met"
        for item in results
        if item["importance"] == "mandatory"
    )

    print("PASS: Strong resume")


def test_missing_mandatory_skill():
    resume = """
    Bachelor's graduate with 7 years experience.
    Skilled in Python.
    """

    results = match_requirements(resume, requirements)

    sql = [
        item for item in results
        if item["requirement"] == "sql"
    ]

    assert sql[0]["status"] == "Not mentioned"

    print("PASS: Missing mandatory skill")


def test_contradicted_experience():
    resume = """
    Bachelor's graduate with 2 years experience.
    Skilled in Python and SQL.
    """

    results = match_requirements(resume, requirements)

    experience = [
        item for item in results
        if item["type"] == "experience"
    ]

    assert experience[0]["status"] == "Contradicted"

    print("PASS: Insufficient experience")


def test_unrelated_resume():
    resume = """
    High School graduate with 1 year experience.
    Skilled in painting, cooking and gardening.
    """

    results = match_requirements(resume, requirements)

    met_mandatory = [
        item for item in results
        if item["importance"] == "mandatory"
        and item["status"] == "Met"
    ]

    assert len(met_mandatory) == 0

    print("PASS: Unrelated resume")


def test_empty_resume():
    results = match_requirements("", requirements)

    assert all(
        item["status"] == "Not mentioned"
        for item in results
    )

    print("PASS: Empty resume")


if __name__ == "__main__":
    test_strong_resume()
    test_missing_mandatory_skill()
    test_contradicted_experience()
    test_unrelated_resume()
    test_empty_resume()

    print("\nAll matching stress tests passed!")
