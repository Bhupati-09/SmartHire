import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from src.cleaning import clean_text

sample_resume = "  PYTHON Developer   with MACHINE LEARNING experience  "

cleaned = clean_text(sample_resume)

print("Original:", sample_resume)
print("Cleaned:", cleaned)

# Additional tests
print(clean_text("SQL    AND     PYTHON"))
print(clean_text("   "))
print(clean_text(None))
