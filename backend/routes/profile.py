from flask import Blueprint, request, jsonify, g
from backend.models.models import db, Profile
from backend.utils.auth_middleware import jwt_required
import os, uuid
from backend.config import Config

profile_bp = Blueprint('profile', __name__)

@profile_bp.route('/get', methods=['GET'])
@jwt_required
def get_profile():
    user    = g.user
    profile = user.profile
    return jsonify({
        'name':        user.name,
        'email':       user.email,
        'bio':         profile.bio if profile else '',
        'profile_pic': profile.profile_pic if profile else 'default.png',
        'joined':      user.created_at.strftime('%B %Y')
    }), 200


@profile_bp.route('/update', methods=['PUT'])
@jwt_required
def update_profile():
    user    = g.user
    profile = user.profile

    # text fields
    name = request.form.get('name', '').strip()
    bio  = request.form.get('bio',  '').strip()
    if name:
        user.name = name
    if bio is not None:
        profile.bio = bio

    # profile pic upload
    pic = request.files.get('profile_pic')
    if pic and pic.filename:
        ext      = pic.filename.rsplit('.', 1)[-1].lower()
        filename = f"{uuid.uuid4().hex}.{ext}"
        pic_dir  = os.path.join(Config.UPLOAD_FOLDER, 'profile_pics')
        os.makedirs(pic_dir, exist_ok=True)
        pic.save(os.path.join(pic_dir, filename))
        profile.profile_pic = filename

    db.session.commit()
    return jsonify({'message': 'Profile updated'}), 200
