
from src.semantic_similarity import calculate_semantic_similarity

resume = """
Developed predictive machine learning models using Python.
Experienced in data analysis and building intelligent applications.
"""

jd = """
Looking for an ML engineer skilled in Python,
predictive modeling, and developing AI applications.
"""

score = calculate_semantic_similarity(resume, jd)

print("Semantic similarity:", score)

# Empty input should safely return zero.
print(
    "Empty input:",
    calculate_semantic_similarity("", jd)
)
