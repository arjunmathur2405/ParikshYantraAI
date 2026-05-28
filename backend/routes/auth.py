from flask import Blueprint, request, jsonify
import bcrypt, jwt, datetime
from backend.models.models import db, User, Profile
from backend.config import Config

auth_bp = Blueprint('auth', __name__)

# ── Signup ──────────────────────────────────────────────
@auth_bp.route('/signup', methods=['POST'])
def signup():
    data = request.get_json()
    name     = data.get('name', '').strip()
    email    = data.get('email', '').strip().lower()
    password = data.get('password', '')

    if not name or not email or not password:
        return jsonify({'error': 'All fields required'}), 400

    if User.query.filter_by(email=email).first():
        return jsonify({'error': 'Email already registered'}), 409

    hashed = bcrypt.hashpw(password.encode(), bcrypt.gensalt()).decode()
    user    = User(name=name, email=email, password_hash=hashed)
    db.session.add(user)
    db.session.flush()   # get user.id before commit

    profile = Profile(user_id=user.id)
    db.session.add(profile)
    db.session.commit()

    token = _make_token(user.id)
    return jsonify({'token': token, 'user': user.to_dict()}), 201


# ── Login ───────────────────────────────────────────────
@auth_bp.route('/login', methods=['POST'])
def login():
    data     = request.get_json()
    email    = data.get('email', '').strip().lower()
    password = data.get('password', '')

    user = User.query.filter_by(email=email).first()
    if not user or not bcrypt.checkpw(password.encode(), user.password_hash.encode()):
        return jsonify({'error': 'Invalid email or password'}), 401

    token = _make_token(user.id)
    return jsonify({'token': token, 'user': user.to_dict()}), 200


# ── Helper ──────────────────────────────────────────────
def _make_token(user_id):
    payload = {
        'user_id': user_id,
        'exp':     datetime.datetime.utcnow() + datetime.timedelta(hours=24)
    }
    return jwt.encode(payload, Config.SECRET_KEY, algorithm='HS256')
