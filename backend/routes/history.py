from flask import Blueprint, jsonify, g
from backend.models.models import Submission
from backend.utils.auth_middleware import jwt_required

history_bp = Blueprint('history', __name__)

@history_bp.route('/all', methods=['GET'])
@jwt_required
def get_all():
    subs = Submission.query.filter_by(user_id=g.user.id)\
                           .order_by(Submission.submitted_at.desc()).all()
    return jsonify([s.to_dict() for s in subs]), 200
