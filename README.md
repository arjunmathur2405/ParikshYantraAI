# 🎓 EduCheck AI

AI-powered answer sheet evaluation system. Upload handwritten answer sheets, get instant marks and feedback using NLP + ML.

---

## Tech Stack

| Layer      | Technology                              |
|------------|-----------------------------------------|
| Backend    | Python, Flask, SQLAlchemy               |
| Database   | SQLite (3NF normalized schema)          |
| Auth       | JWT (PyJWT) + bcrypt                    |
| NLP        | TF-IDF, Cosine Similarity, RAKE-NLTK    |
| ML Model   | Random Forest Regressor (scikit-learn)  |
| OCR        | EasyOCR (handwritten image → text)      |
| Frontend   | HTML, CSS, Vanilla JavaScript, Chart.js |

---

## Project Structure

```
educheck-ai/
├── backend/
│   ├── app.py              # Flask entry point
│   ├── config.py           # Configuration
│   ├── models/models.py    # DB tables (User, Profile, Submission, Result)
│   ├── routes/
│   │   ├── auth.py         # /api/auth/signup  /api/auth/login
│   │   ├── profile.py      # /api/profile/get  /api/profile/update
│   │   ├── checker.py      # /api/check/submit /api/check/result/<id>
│   │   └── history.py      # /api/history/all
│   └── utils/
│       ├── scorer.py       # TF-IDF + Semantic + RAKE scoring
│       └── predictor.py    # ML model load + predict
├── ml_training/
│   ├── dataset_dbms.json   # 15 DBMS Q&A pairs
│   ├── dataset_english.json# 15 English Q&A pairs
│   └── train_model.py      # Training script
├── models_saved/
│   ├── model_dbms.pkl
│   └── model_english.pkl
├── frontend/
│   ├── index.html          # Login
│   ├── signup.html
│   ├── dashboard.html
│   ├── profile.html
│   ├── check.html          # Upload + submit
│   ├── result.html         # Score + charts
│   ├── history.html
│   └── css/style.css
└── requirements.txt
```

---

## Setup & Run

```bash
# 1. Install dependencies
pip install -r requirements.txt

# 2. Train ML models (first time only)
python ml_training/train_model.py

# 3. Start Flask server
python -m backend.app

# 4. Open browser
# http://localhost:5000
```

---

## API Endpoints

```
POST  /api/auth/signup          { name, email, password }
POST  /api/auth/login           { email, password }
GET   /api/profile/get          Bearer token
PUT   /api/profile/update       Bearer token, form-data
POST  /api/check/submit         Bearer token, subject + answer_sheet / answer_text
GET   /api/check/result/<id>    Bearer token
GET   /api/history/all          Bearer token
```

---

## Database Schema

```
users       → id, name, email, password_hash, created_at
profiles    → id, user_id (FK), bio, profile_pic, updated_at
submissions → id, user_id (FK), subject, answer_sheet_path, submitted_at
results     → id, submission_id (FK), tfidf_score, sbert_score, ml_score,
               final_score, marks_obtained, max_marks, grade, feedback
```

---

## AI/ML Pipeline

```
Image Upload
    ↓
EasyOCR  →  Extracted Text
    ↓
Layer 1: TF-IDF Cosine Similarity   (classical NLP)
Layer 2: Character n-gram Semantic  (SBERT in production)
Layer 3: RAKE Keyword Coverage      (partial marking)
    ↓
Random Forest Regressor             (trained on 75 samples/subject)
    ↓
Weighted Final Score
final = 0.50×ML + 0.30×Semantic + 0.20×TF-IDF
    ↓
Grade (A/B/C/D) + Feedback + Missing Keywords
```

---

## Interview Talking Points

**DBMS** — 3NF normalized schema, FK relationships, indexing on user_id, ORM prevents SQL injection

**OS** — Flask multi-threaded server handles concurrent requests, file I/O for uploads

**CN** — REST API with proper HTTP methods, CORS enabled, JWT stateless auth over HTTP, client-server model

**NLP** — Tokenization, TF-IDF vectorization, cosine similarity, RAKE keyword extraction, semantic similarity

**ML** — Feature engineering (4 features), Random Forest ensemble, regression for mark prediction, MAE evaluation

**System Design** — Monolithic now, can split ML as microservice, add Redis+Celery for async OCR, SQLite → PostgreSQL for scale
