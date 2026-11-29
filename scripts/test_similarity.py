
from src.similarity import (
    fit_tfidf,
    calculate_tfidf_similarity,
)


# Simulated training corpus.
training_documents = [
    "Python developer with machine learning experience",
    "Java backend developer using Spring Boot",
    "Frontend developer using React and JavaScript",
    "Data scientist working with statistics and pandas",
]

# Fit only on training documents.
vectorizer = fit_tfidf(training_documents)

resume = """
Built predictive models using Python and machine learning.
"""

job_description = """
Looking for a Python developer to build machine learning models.
"""

score = calculate_tfidf_similarity(
    resume,
    job_description,
    vectorizer,
)

print("TF-IDF similarity:", score)
