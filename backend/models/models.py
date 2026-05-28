from flask_sqlalchemy import SQLAlchemy
from datetime import datetime

db = SQLAlchemy()

# ─────────────────────────────────────────
# Table 1: users
# ─────────────────────────────────────────
class User(db.Model):
    __tablename__ = 'users'

    id            = db.Column(db.Integer, primary_key=True)
    name          = db.Column(db.String(100), nullable=False)
    email         = db.Column(db.String(150), unique=True, nullable=False, index=True)
    password_hash = db.Column(db.String(256), nullable=False)
    created_at    = db.Column(db.DateTime, default=datetime.utcnow)

    # One-to-one with Profile, one-to-many with Submission
    profile     = db.relationship('Profile',    backref='user', uselist=False, cascade='all, delete-orphan')
    submissions = db.relationship('Submission', backref='user', lazy=True,     cascade='all, delete-orphan')

    def to_dict(self):
        return { 'id': self.id, 'name': self.name, 'email': self.email,
                 'created_at': self.created_at.isoformat() }


# ─────────────────────────────────────────
# Table 2: profiles  (1NF, 2NF, 3NF — no partial/transitive dependency)
# ─────────────────────────────────────────
class Profile(db.Model):
    __tablename__ = 'profiles'

    id          = db.Column(db.Integer, primary_key=True)
    user_id     = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False, unique=True)
    bio         = db.Column(db.Text, default='')
    profile_pic = db.Column(db.String(256), default='default.png')
    updated_at  = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    def to_dict(self):
        return { 'bio': self.bio, 'profile_pic': self.profile_pic }


# ─────────────────────────────────────────
# Table 3: submissions  (FK → users)
# ─────────────────────────────────────────
class Submission(db.Model):
    __tablename__ = 'submissions'

    id                  = db.Column(db.Integer, primary_key=True)
    user_id             = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False, index=True)
    subject             = db.Column(db.String(50), nullable=False)   # 'dbms' | 'english'
    answer_sheet_path   = db.Column(db.String(256), nullable=False)
    question_paper_path = db.Column(db.String(256), nullable=True)
    submitted_at        = db.Column(db.DateTime, default=datetime.utcnow)

    # One-to-one with Result
    result = db.relationship('Result', backref='submission', uselist=False, cascade='all, delete-orphan')

    def to_dict(self):
        return {
            'id':           self.id,
            'subject':      self.subject,
            'submitted_at': self.submitted_at.isoformat(),
            'result':       self.result.to_dict() if self.result else None
        }


# ─────────────────────────────────────────
# Table 4: results  (FK → submissions)
# ─────────────────────────────────────────
class Result(db.Model):
    __tablename__ = 'results'

    id               = db.Column(db.Integer, primary_key=True)
    submission_id    = db.Column(db.Integer, db.ForeignKey('submissions.id'), nullable=False, unique=True)
    extracted_text   = db.Column(db.Text)
    tfidf_score      = db.Column(db.Float)
    sbert_score      = db.Column(db.Float)
    ml_score         = db.Column(db.Float)
    final_score      = db.Column(db.Float)   # 0.0 – 1.0 normalized
    marks_obtained   = db.Column(db.Float)
    max_marks        = db.Column(db.Float)
    grade            = db.Column(db.String(5))
    feedback         = db.Column(db.Text)
    missing_keywords = db.Column(db.Text)    # stored as comma-separated string
    created_at       = db.Column(db.DateTime, default=datetime.utcnow)

    def to_dict(self):
        return {
            'tfidf_score':      round(self.tfidf_score or 0, 3),
            'sbert_score':      round(self.sbert_score or 0, 3),
            'ml_score':         round(self.ml_score or 0, 3),
            'final_score':      round(self.final_score or 0, 3),
            'marks_obtained':   self.marks_obtained,
            'max_marks':        self.max_marks,
            'grade':            self.grade,
            'feedback':         self.feedback,
            'missing_keywords': self.missing_keywords.split(',') if self.missing_keywords else [],
            'extracted_text':   self.extracted_text,
        }
