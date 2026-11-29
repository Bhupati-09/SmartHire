
from src.predict import predict_candidate


resume = """
Bachelor's degree in Computer Science.
5 years of professional experience.
Python developer with experience building backend applications.
Worked with SQL, Docker, Java and AWS.
"""

job_description = """
We are hiring a Backend Engineer.
Must have Python, SQL, Java and Docker.
At least 3 years of experience required.
A Bachelor's degree is required.
AWS is preferred.
"""

result = predict_candidate(
    resume,
    job_description
)

print("\n========== SMART HIRE RESULT ==========")

for key, value in result.items():
    print(f"{key}: {value}")
