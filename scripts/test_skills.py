import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from src.extractors import extract_skills

resume = """
Experienced developer with Python, JavaScript,
SQL, Machine Learning, Pandas, AWS and sklearn.
"""

skills = extract_skills(resume)
print(skills)
assert "scikit-learn" in skills