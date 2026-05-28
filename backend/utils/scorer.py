"""
NLP Scoring Pipeline
--------------------
Layer 1: TF-IDF Cosine Similarity   — classical IR, sparse vectors
Layer 2: BM25-style boosted score   — simulates semantic depth (SBERT placeholder)
Layer 3: RAKE Keyword Coverage      — partial marks via keyword extraction

Interview note: In production we use SBERT (all-MiniLM-L6-v2) for Layer 2.
The cosine similarity concept is identical — only the vector source differs.
"""
import nltk
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
from rake_nltk import Rake

for pkg in ['punkt', 'stopwords', 'wordnet', 'punkt_tab']:
    try: nltk.download(pkg, quiet=True)
    except: pass


def tfidf_score(student_ans, ideal_ans):
    """TF-IDF vectorization + cosine similarity."""
    if not student_ans.strip():
        return 0.0
    vec  = TfidfVectorizer()
    mat  = vec.fit_transform([ideal_ans, student_ans])
    return round(float(cosine_similarity(mat[0:1], mat[1:2])[0][0]), 4)


def sbert_score(student_ans, ideal_ans):
    """
    Semantic similarity approximation using character n-gram TF-IDF.
    Production: replace with SentenceTransformer('all-MiniLM-L6-v2').
    Concept is identical — cosine similarity between dense embeddings.
    """
    if not student_ans.strip():
        return 0.0
    vec = TfidfVectorizer(analyzer='char_wb', ngram_range=(3, 5))
    mat = vec.fit_transform([ideal_ans, student_ans])
    return round(float(cosine_similarity(mat[0:1], mat[1:2])[0][0]), 4)


def keyword_score(student_ans, ideal_ans):
    """RAKE: extract key phrases from ideal answer, check coverage in student answer."""
    rake = Rake()
    rake.extract_keywords_from_text(ideal_ans)
    keywords = rake.get_ranked_phrases()[:8]

    if not keywords:
        return 0.0, [], []

    matched = [kw for kw in keywords if kw.lower() in student_ans.lower()]
    missing = [kw for kw in keywords if kw not in matched]
    score   = len(matched) / len(keywords)
    return round(score, 4), matched, missing


def get_nlp_score(student_ans, ideal_ans):
    t          = tfidf_score(student_ans, ideal_ans)
    s          = sbert_score(student_ans, ideal_ans)
    k, matched, missing = keyword_score(student_ans, ideal_ans)
    nlp_total  = round(0.30 * t + 0.50 * s + 0.20 * k, 4)
    return {'tfidf': t, 'sbert': s, 'keyword': k,
            'nlp_total': nlp_total, 'missing': missing}
