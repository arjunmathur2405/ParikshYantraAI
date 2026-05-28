import joblib, os, numpy as np
from backend.utils.scorer import get_nlp_score

MODELS_DIR = os.path.join(os.path.dirname(__file__), '..', '..', 'models_saved')


def _load_model(subject):
    path = os.path.join(MODELS_DIR, f'model_{subject}.pkl')
    if not os.path.exists(path):
        return None
    return joblib.load(path)


def predict(student_ans, ideal_ans, subject, max_marks=10):
    """
    Full prediction pipeline:
    1. Get NLP scores (TF-IDF, SBERT, RAKE)
    2. Use ML model to predict marks (if trained model exists)
    3. Combine NLP + ML for final score
    4. Generate grade and feedback
    """
    scores = get_nlp_score(student_ans, ideal_ans)
    t, s, k = scores['tfidf'], scores['sbert'], scores['keyword']

    model = _load_model(subject)

    if model:
        # features same as training: [tfidf, sbert, keyword, length_ratio]
        len_ratio  = min(len(student_ans.split()) / max(len(ideal_ans.split()), 1), 1.0)
        features   = np.array([[t, s, k, len_ratio]])
        ml_score   = float(model.predict(features)[0])
        ml_score   = max(0.0, min(1.0, ml_score))   # clamp 0-1
    else:
        # fallback: use NLP score only (before model is trained)
        ml_score = scores['nlp_total']

    # weighted final
    final = (0.50 * ml_score) + (0.30 * s) + (0.20 * t)
    final = round(max(0.0, min(1.0, final)), 4)

    marks_obtained = round(final * max_marks, 1)
    pct            = final * 100

    grade = 'A' if pct >= 80 else 'B' if pct >= 60 else 'C' if pct >= 40 else 'D'

    feedback = _feedback(grade, scores['missing'], pct)

    return {
        'tfidf_score':      t,
        'sbert_score':      s,
        'ml_score':         round(ml_score, 4),
        'final_score':      final,
        'marks_obtained':   marks_obtained,
        'max_marks':        max_marks,
        'grade':            grade,
        'feedback':         feedback,
        'missing_keywords': scores['missing'],
    }


def _feedback(grade, missing, pct):
    base = {
        'A': 'Excellent! You have covered all key concepts clearly.',
        'B': 'Good answer. A few more details would make it perfect.',
        'C': 'Partial answer. Important concepts are missing.',
        'D': 'Answer needs significant improvement. Review the topic.'
    }[grade]

    if missing:
        base += f" Missing concepts: {', '.join(missing[:4])}."
    return base
