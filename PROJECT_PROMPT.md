# EduCheck AI — Complete Project Prompt

## Project ka ek line summary
Ek web application banao jisme students handwritten answer sheets upload karein, AI/ML model unhe check kare, marks aur detailed feedback de, aur PDF report generate kare.

---

## Tech Stack (exactly yahi use karna hai)

- **Backend:** Python 3.10+, Flask, SQLAlchemy ORM
- **Database:** SQLite (file: database.db)
- **Authentication:** JWT (PyJWT), bcrypt password hashing
- **OCR:** EasyOCR (handwritten image → text)
- **NLP:** NLTK (tokenize, stopword, lemmatize), scikit-learn (TF-IDF), sentence-transformers (SBERT - model: all-MiniLM-L6-v2), rake-nltk (keyword extraction)
- **ML Model:** Random Forest Regressor (scikit-learn), saved with joblib
- **PDF Report:** WeasyPrint + Jinja2 HTML template
- **Frontend:** Pure HTML, CSS, Vanilla JavaScript (no React, no Vue, no framework)
- **Charts:** Chart.js (CDN)

---

## Folder Structure (exactly yahi banana hai)

```
educheck-ai/
├── backend/
│   ├── app.py                  # Flask app entry point, CORS, blueprint register
│   ├── config.py               # Config class (SECRET_KEY, DB_URI, UPLOAD_FOLDER)
│   ├── extensions.py           # db = SQLAlchemy(), jwt setup
│   ├── models/
│   │   ├── __init__.py
│   │   └── models.py           # User, Profile, Submission, Result tables
│   ├── routes/
│   │   ├── __init__.py
│   │   ├── auth.py             # /api/auth/signup, /api/auth/login
│   │   ├── profile.py          # /api/profile/get, /api/profile/update
│   │   ├── checker.py          # /api/check/submit, /api/check/result/<id>
│   │   └── history.py          # /api/history/all
│   └── utils/
│       ├── __init__.py
│       ├── ocr.py              # EasyOCR pipeline
│       ├── preprocessor.py     # NLTK text cleaning
│       ├── scorer.py           # TF-IDF + SBERT + RAKE scoring
│       ├── predictor.py        # ML model load + predict
│       └── report_gen.py       # WeasyPrint PDF generator
├── ml_training/
│   ├── dataset_dbms.json       # DBMS Q&A dataset
│   ├── dataset_english.json    # English Q&A dataset
│   └── train_model.py          # Training script
├── models_saved/
│   ├── model_dbms.pkl          # Trained RF model for DBMS
│   └── model_english.pkl       # Trained RF model for English
├── frontend/
│   ├── index.html              # Landing + Login page
│   ├── signup.html             # Signup page
│   ├── dashboard.html          # After login home
│   ├── profile.html            # View + Edit profile
│   ├── check.html              # Upload answer sheet page
│   ├── result.html             # Show result + charts
│   ├── history.html            # Past submissions
│   ├── css/
│   │   └── style.css           # Global styles, CSS variables, dark mode ready
│   └── js/
│       ├── auth.js             # Login/Signup API calls, JWT store in localStorage
│       ├── dashboard.js        # Dashboard data fetch
│       ├── profile.js          # Profile fetch + update
│       ├── check.js            # File upload + submission
│       └── result.js           # Result display + Chart.js charts
├── uploads/
│   ├── answer_sheets/          # Uploaded answer sheet images
│   └── question_papers/        # Uploaded question paper images
├── reports/                    # Generated PDF reports
├── requirements.txt
└── README.md
```

---

## Database Schema (SQLAlchemy models - 3NF normalized)

```python
# Table 1: users
class User(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    email = db.Column(db.String(150), unique=True, nullable=False)
    password_hash = db.Column(db.String(256), nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    profile = db.relationship('Profile', backref='user', uselist=False)
    submissions = db.relationship('Submission', backref='user', lazy=True)

# Table 2: profiles
class Profile(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    bio = db.Column(db.Text, default='')
    profile_pic = db.Column(db.String(256), default='default.png')
    updated_at = db.Column(db.DateTime, default=datetime.utcnow)

# Table 3: submissions
class Submission(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    subject = db.Column(db.String(50), nullable=False)  # 'dbms' or 'english'
    question_paper_path = db.Column(db.String(256))
    answer_sheet_path = db.Column(db.String(256), nullable=False)
    submitted_at = db.Column(db.DateTime, default=datetime.utcnow)
    result = db.relationship('Result', backref='submission', uselist=False)

# Table 4: results
class Result(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    submission_id = db.Column(db.Integer, db.ForeignKey('submission.id'), nullable=False)
    extracted_text = db.Column(db.Text)
    ml_score = db.Column(db.Float)
    nlp_score = db.Column(db.Float)
    final_score = db.Column(db.Float)
    max_marks = db.Column(db.Float)
    grade = db.Column(db.String(5))
    feedback = db.Column(db.Text)
    missing_keywords = db.Column(db.Text)  # JSON string
    report_path = db.Column(db.String(256))
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
```

---

## API Endpoints (REST - exact routes)

```
POST   /api/auth/signup          # { name, email, password } → { token, user }
POST   /api/auth/login           # { email, password } → { token, user }

GET    /api/profile/get          # Header: Authorization: Bearer <token> → profile data
PUT    /api/profile/update       # Header: Bearer token, body: { name, bio, profile_pic(file) }

POST   /api/check/submit         # Bearer token, multipart: { subject, answer_sheet, question_paper }
GET    /api/check/result/<id>    # Bearer token → full result with scores
GET    /api/check/download/<id>  # Bearer token → PDF file download

GET    /api/history/all          # Bearer token → list of all submissions
```

---

## AI/ML Pipeline (yahi main cheez hai - detail mein samjho)

### Step 1: OCR
```python
# ocr.py
import easyocr
reader = easyocr.Reader(['en'], gpu=False)

def extract_text(image_path):
    results = reader.readtext(image_path)
    text = ' '.join([res[1] for res in results])
    return text.strip()
```

### Step 2: Text Preprocessing
```python
# preprocessor.py
import nltk
from nltk.tokenize import word_tokenize
from nltk.corpus import stopwords
from nltk.stem import WordNetLemmatizer

def preprocess(text):
    tokens = word_tokenize(text.lower())
    tokens = [t for t in tokens if t.isalpha()]
    tokens = [t for t in tokens if t not in stopwords.words('english')]
    lemmatizer = WordNetLemmatizer()
    tokens = [lemmatizer.lemmatize(t) for t in tokens]
    return ' '.join(tokens)
```

### Step 3: Three-layer NLP Scoring
```python
# scorer.py
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
from sentence_transformers import SentenceTransformer
from rake_nltk import Rake

sbert_model = SentenceTransformer('all-MiniLM-L6-v2')

def get_tfidf_score(student_answer, ideal_answer):
    vectorizer = TfidfVectorizer()
    tfidf = vectorizer.fit_transform([ideal_answer, student_answer])
    score = cosine_similarity(tfidf[0:1], tfidf[1:2])[0][0]
    return float(score)

def get_sbert_score(student_answer, ideal_answer):
    embeddings = sbert_model.encode([ideal_answer, student_answer])
    score = cosine_similarity([embeddings[0]], [embeddings[1]])[0][0]
    return float(score)

def get_keyword_score(student_answer, ideal_answer):
    rake = Rake()
    rake.extract_keywords_from_text(ideal_answer)
    keywords = rake.get_ranked_phrases()[:10]
    matched = sum(1 for kw in keywords if kw.lower() in student_answer.lower())
    score = matched / len(keywords) if keywords else 0
    return float(score), keywords

def get_nlp_score(student_answer, ideal_answer):
    tfidf = get_tfidf_score(student_answer, ideal_answer)
    sbert = get_sbert_score(student_answer, ideal_answer)
    keyword_score, keywords = get_keyword_score(student_answer, ideal_answer)
    nlp_score = (0.30 * tfidf) + (0.50 * sbert) + (0.20 * keyword_score)
    return nlp_score, tfidf, sbert, keyword_score, keywords
```

### Step 4: ML Model Training
```python
# train_model.py
import json, joblib
import numpy as np
from sklearn.ensemble import RandomForestRegressor
from sklearn.model_selection import train_test_split

# Dataset format:
# { "questions": [ { "question": "...", "ideal_answer": "...", "max_marks": 5,
#                    "keywords": [...], "sample_answers": [{"answer":"..","marks":5,"feedback":".."}] } ] }

def extract_features(student_answer, ideal_answer):
    tfidf_score = get_tfidf_score(student_answer, ideal_answer)
    sbert_score = get_sbert_score(student_answer, ideal_answer)
    kw_score, _ = get_keyword_score(student_answer, ideal_answer)
    length_ratio = min(len(student_answer.split()) / max(len(ideal_answer.split()), 1), 1.0)
    return [tfidf_score, sbert_score, kw_score, length_ratio]

# Features: [tfidf_score, sbert_score, keyword_score, length_ratio]
# Target: marks (normalized 0-1 = marks/max_marks)

# Train: RandomForestRegressor(n_estimators=100, random_state=42)
# Save: joblib.dump(model, 'models_saved/model_dbms.pkl')
```

### Step 5: Final Score Combining
```python
# predictor.py
def predict_final(student_answer, ideal_answer, subject, max_marks):
    # NLP scores
    nlp_score, tfidf, sbert, kw_score, keywords = get_nlp_score(student_answer, ideal_answer)

    # ML model prediction
    features = [tfidf, sbert, kw_score, length_ratio]
    model = joblib.load(f'models_saved/model_{subject}.pkl')
    ml_score_normalized = model.predict([features])[0]  # 0 to 1

    # Weighted combine
    final_normalized = (0.50 * ml_score_normalized) + (0.30 * sbert) + (0.20 * tfidf)
    final_marks = round(final_normalized * max_marks, 2)

    # Grade
    pct = final_normalized * 100
    grade = 'A' if pct >= 80 else 'B' if pct >= 60 else 'C' if pct >= 40 else 'D'

    # Feedback
    missing = [kw for kw in keywords if kw.lower() not in student_answer.lower()]
    feedback = generate_feedback(grade, missing, pct)

    return { 'ml_score': ml_score_normalized, 'nlp_score': nlp_score,
             'final_marks': final_marks, 'grade': grade, 'feedback': feedback,
             'missing_keywords': missing }
```

---

## Dataset Format (dono JSON files yahi structure follow karein)

```json
{
  "subject": "dbms",
  "max_marks_per_question": 5,
  "questions": [
    {
      "id": 1,
      "question": "What is a primary key in DBMS?",
      "ideal_answer": "A primary key is a unique identifier for each record in a database table. It cannot contain NULL values and each table can have only one primary key. It ensures entity integrity.",
      "max_marks": 5,
      "keywords": ["unique", "identifier", "null", "entity integrity", "table", "record"],
      "sample_answers": [
        {
          "answer": "Primary key uniquely identifies each row in a table and cannot be null. It ensures entity integrity.",
          "marks": 5,
          "feedback": "Excellent answer. All key concepts covered."
        },
        {
          "answer": "Primary key is used to identify records in database table uniquely",
          "marks": 3,
          "feedback": "Good but missed null constraint and entity integrity."
        },
        {
          "answer": "Primary key is a key in database",
          "marks": 1,
          "feedback": "Very incomplete. Mention uniqueness, null constraint, and purpose."
        },
        {
          "answer": "I don't know",
          "marks": 0,
          "feedback": "No relevant content found."
        }
      ]
    }
  ]
}
```

DBMS mein ye 15 questions cover karo:
Primary Key, Foreign Key, Normalization, 1NF 2NF 3NF, ACID properties, Joins (inner/outer/left/right), Indexing, Transactions, ER Diagram, SQL vs NoSQL, Triggers, Views, Stored Procedures, Deadlock, Concurrency Control

English mein ye 15 questions cover karo:
Noun definition, Verb tenses, Adjective vs Adverb, Active Passive voice, Direct Indirect speech, Synonym/Antonym, Idioms, Paragraph writing, Essay structure, Letter writing format, Comprehension passage, Parts of speech, Sentence types, Figures of speech, Punctuation rules

---

## Frontend Pages (exact functionality)

### index.html (Login page)
- Login form: email + password
- "Don't have account? Sign Up" link
- On submit: POST /api/auth/login → save token in localStorage → redirect to dashboard.html
- Show error message if login fails

### signup.html
- Form: name, email, password, confirm password
- Client-side validation (password match, email format)
- POST /api/auth/signup → auto login → redirect dashboard

### dashboard.html
- Navbar: logo, profile pic, logout button
- Welcome card: "Hello, {name}"
- Stats cards: Total Submissions, Average Score, Best Grade
- Recent submissions table (last 5)
- Big button: "Check Answer Sheet" → check.html

### profile.html
- Profile pic display + upload button (image preview JS se)
- Editable fields: name, bio
- Save button → PUT /api/profile/update
- Show success/error toast

### check.html
- Subject dropdown: DBMS / English
- File upload area 1: Answer Sheet (image - jpg/png) - drag & drop
- File upload area 2: Question Paper (image - optional)
- Image preview after selecting
- Submit button → POST /api/check/submit
- Loading spinner with steps: "Extracting text... → Analyzing... → Generating report..."
- On success → redirect to result.html?id={submission_id}

### result.html
- Score display: big circle gauge (Chart.js doughnut) showing percentage
- Grade badge (A/B/C/D) with color
- Marks: X / Y
- Extracted text (collapsible)
- Score breakdown bar chart: TF-IDF score, SBERT score, ML score
- Missing concepts list (red tags)
- Feedback text paragraph
- Download PDF button → GET /api/check/download/{id}
- "Check Another" button

### history.html
- Table: Subject | Date | Score | Grade | Actions
- Actions: View Result, Download PDF
- Pagination (5 per page)

---

## CSS Design System

```css
:root {
  --primary: #6C63FF;
  --primary-dark: #5A52D5;
  --success: #2ECC71;
  --warning: #F39C12;
  --danger: #E74C3C;
  --bg: #F8F9FA;
  --card: #FFFFFF;
  --text: #2C3E50;
  --text-muted: #7F8C8D;
  --border: #E0E0E0;
  --radius: 12px;
  --shadow: 0 2px 12px rgba(0,0,0,0.08);
}
/* Dark mode: prefers-color-scheme: dark — bg: #1A1A2E, card: #16213E */
/* Font: Google Fonts — Inter */
/* All pages same navbar, same card style, same button style */
```

---

## requirements.txt (exact versions)

```
flask==3.0.0
flask-sqlalchemy==3.1.1
flask-cors==4.0.0
PyJWT==2.8.0
bcrypt==4.1.2
easyocr==1.7.1
nltk==3.8.1
scikit-learn==1.3.2
sentence-transformers==2.3.1
rake-nltk==1.0.6
WeasyPrint==60.2
Jinja2==3.1.2
joblib==1.3.2
Pillow==10.2.0
numpy==1.26.3
```

---

## JWT Authentication Flow (exact implementation)

```
Signup/Login → Server returns JWT token (expires: 24h)
Frontend → localStorage.setItem('educheck_token', token)
Every API call → headers: { 'Authorization': 'Bearer ' + token }
Backend decorator:
  @jwt_required (custom decorator)
  → reads token from header
  → verifies with PyJWT
  → attaches user_id to request context
Logout → localStorage.removeItem('educheck_token') → redirect login
```

---

## PDF Report Content (WeasyPrint se generate ho)

Report mein ye sections hon:
1. Header: EduCheck AI logo + Student name + Date
2. Summary box: Subject | Score | Grade | Max Marks
3. Score breakdown table: TF-IDF Score | SBERT Score | ML Score | Final Score
4. Extracted Answer Text (student ka)
5. Feedback paragraph
6. Missing Concepts list
7. Improvement Suggestions
8. Footer: "Generated by EduCheck AI"

---

## Interview Talking Points (ye zaroor yaad karo)

**DBMS:**
"Maine 3NF normalized schema design kiya. 4 tables hain jisme proper foreign key relationships hain. SQLAlchemy ORM use ki jo SQL injection se bachati hai. Indexing user_id pe lagayi hai kyunki submissions query mostly user-based hoti hai."

**OS:**
"Flask development server multi-threaded mode mein chalata hun taaki concurrent requests handle ho sakein. OCR process CPU-intensive hai isliye isko main thread se alag rakhna better hoga — production mein Celery task queue use karenge."

**CN:**
"REST API banai hai proper HTTP methods se — POST for create, GET for read, PUT for update. CORS enable ki hai taaki frontend alag port pe bhi kaam kare. JWT stateless authentication deta hai — server pe session store nahi karna padta."

**ML/NLP:**
"Teen layer ka scoring system hai: TF-IDF classical IR approach hai jo exact word match karta hai. SBERT transformer-based hai jo semantic meaning samajhta hai — student alag words mein same concept likhe toh bhi marks milenge. RAKE keyword extraction se partial marking implement ki. Teeno ko Random Forest se combine kiya jo ensemble method hai."

**System Design:**
"Current architecture monolithic hai — demo ke liye perfect. Scale karna ho toh: ML model alag FastAPI service pe jaayega, OCR async task queue (Celery+Redis) mein jaayega, SQLite ko PostgreSQL se replace karenge."

---

## Coding karne ka order (step by step)

1. requirements.txt install karo
2. backend/config.py + extensions.py
3. backend/models/models.py (database tables)
4. backend/app.py (Flask app setup)
5. backend/routes/auth.py (signup + login)
6. backend/utils/ocr.py
7. backend/utils/preprocessor.py
8. backend/utils/scorer.py
9. ml_training/dataset_dbms.json (15 questions)
10. ml_training/dataset_english.json (15 questions)
11. ml_training/train_model.py + run it → model pkl files generate
12. backend/utils/predictor.py
13. backend/utils/report_gen.py
14. backend/routes/checker.py
15. backend/routes/profile.py
16. backend/routes/history.py
17. frontend/css/style.css
18. frontend/index.html + auth.js
19. frontend/signup.html
20. frontend/dashboard.html + dashboard.js
21. frontend/profile.html + profile.js
22. frontend/check.html + check.js
23. frontend/result.html + result.js
24. frontend/history.html
25. README.md

---

## Important Notes for AI

- Har file complete likho, koi placeholder mat chhodo
- Backend aur Frontend alag ports pe chalenge: Backend :5000, Frontend files directly browser se open honge ya Live Server se
- CORS backend mein enable karo: `CORS(app, origins="*")`
- File upload ke baad path database mein store karo, actual file uploads/ folder mein save karo
- JWT token har protected route pe verify karo
- Agar OCR ke liye actual image nahi hai demo mein, toh ek fallback text input bhi rakhna (testing ke liye)
- ML model train karne ke baad models_saved/ folder mein save karo, predictor.py wahan se load kare
- NLTK downloads app start pe karo: `nltk.download('punkt')`, `nltk.download('stopwords')`, `nltk.download('wordnet')`
- Sab error responses JSON format mein hon: `{"error": "message", "status": 400}`
