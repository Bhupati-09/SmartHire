
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity


def fit_tfidf(training_documents: list[str]):
    """
    Fit TF-IDF using training documents only.
    """
    vectorizer = TfidfVectorizer(
        stop_words="english",
        ngram_range=(1, 2),
        max_features=5000,
    )

    vectorizer.fit(training_documents)

    return vectorizer


def calculate_tfidf_similarity(
    resume_text: str,
    jd_text: str,
    vectorizer,
) -> float:
    """
    Calculate similarity using an already-fitted vectorizer.
    """

    if not resume_text.strip() or not jd_text.strip():
        return 0.0

    vectors = vectorizer.transform([
        resume_text,
        jd_text,
    ])

    score = cosine_similarity(
        vectors[0:1],
        vectors[1:2],
    )[0][0]

    return round(float(score), 4)
