"""
Train Random Forest Regressor for DBMS and English.
Features: [tfidf, sbert_approx, keyword_coverage, length_ratio]
Target:   marks normalized 0-1

Run: python ml_training/train_model.py
"""
import json, os, sys, joblib
import numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

import nltk
for pkg in ['punkt', 'stopwords', 'wordnet', 'punkt_tab']:
    nltk.download(pkg, quiet=True)

from sklearn.ensemble import RandomForestRegressor
from sklearn.model_selection import train_test_split
from sklearn.metrics import mean_absolute_error
from backend.utils.scorer import tfidf_score, sbert_score, keyword_score


def extract_features(student_ans, ideal_ans):
    t  = tfidf_score(student_ans, ideal_ans)
    s  = sbert_score(student_ans, ideal_ans)
    k, _, _ = keyword_score(student_ans, ideal_ans)
    lr = min(len(student_ans.split()) / max(len(ideal_ans.split()), 1), 1.0)
    return [t, s, k, lr]


def train_subject(dataset_path, subject):
    with open(dataset_path) as f:
        data = json.load(f)

    max_marks = data['max_marks']
    X, y = [], []

    for q in data['questions']:
        ideal = q['ideal_answer']
        for sample in q['sample_answers']:
            feats = extract_features(sample['answer'], ideal)
            label = sample['marks'] / max_marks
            X.append(feats)
            y.append(label)

    X, y = np.array(X), np.array(y)
    print(f"\n[{subject.upper()}] Samples: {len(X)}")

    X_tr, X_te, y_tr, y_te = train_test_split(X, y, test_size=0.2, random_state=42)

    model = RandomForestRegressor(n_estimators=100, random_state=42)
    model.fit(X_tr, y_tr)

    mae = mean_absolute_error(y_te, model.predict(X_te))
    print(f"[{subject.upper()}] MAE: {mae:.4f}  (~{mae*max_marks:.2f} marks error on {max_marks} scale)")

    out_dir  = os.path.join(os.path.dirname(__file__), '..', 'models_saved')
    os.makedirs(out_dir, exist_ok=True)
    out_path = os.path.join(out_dir, f'model_{subject}.pkl')
    joblib.dump(model, out_path)
    print(f"[{subject.upper()}] Saved → {out_path}")


if __name__ == '__main__':
    base = os.path.dirname(__file__)
    train_subject(os.path.join(base, 'dataset_dbms.json'),    'dbms')
    train_subject(os.path.join(base, 'dataset_english.json'), 'english')
    print("\nAll models trained!")
