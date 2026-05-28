from flask import Blueprint, request, jsonify, g
from backend.models.models import db, Submission, Result
from backend.utils.auth_middleware import jwt_required
from backend.utils.predictor import predict
from backend.config import Config
import os, uuid

checker_bp = Blueprint('checker', __name__)

SUBJECTS = {
    'dbms':    {'max_marks': 5,  'ideal': "A primary key uniquely identifies each record in a table. It cannot be null and must be unique. Foreign keys maintain referential integrity between tables. Normalization reduces redundancy using 1NF 2NF 3NF. ACID properties ensure reliable transactions."},
    'english': {'max_marks': 5,  'ideal': "A noun names a person place or thing. Verb shows action. Adjective describes noun. Adverb modifies verb. Active voice subject does action. Passive voice subject receives action. Tenses show time of action."}
}

@checker_bp.route('/submit', methods=['POST'])
@jwt_required
def submit():
    subject = request.form.get('subject', '').lower()
    if subject not in SUBJECTS:
        return jsonify({'error': 'Subject must be dbms or english'}), 400

    answer_file = request.files.get('answer_sheet')
    if not answer_file:
        # allow text fallback for testing
        student_text = request.form.get('answer_text', '').strip()
        if not student_text:
            return jsonify({'error': 'answer_sheet file or answer_text required'}), 400
        answer_path = None
    else:
        ext         = answer_file.filename.rsplit('.', 1)[-1].lower()
        filename    = f"{uuid.uuid4().hex}.{ext}"
        save_dir    = os.path.join(Config.UPLOAD_FOLDER, 'answer_sheets')
        os.makedirs(save_dir, exist_ok=True)
        answer_path = os.path.join(save_dir, filename)
        answer_file.save(answer_path)

        # OCR: try EasyOCR, fallback to filename text for demo
        try:
            import easyocr
            reader      = easyocr.Reader(['en'], gpu=False)
            raw         = reader.readtext(answer_path)
            student_text = ' '.join([r[1] for r in raw]).strip()
        except Exception:
            student_text = request.form.get('answer_text', 'sample answer for demo')

    # question paper (optional)
    qp_file = request.files.get('question_paper')
    qp_path = None
    if qp_file and qp_file.filename:
        qp_name  = f"{uuid.uuid4().hex}.{qp_file.filename.rsplit('.',1)[-1]}"
        qp_dir   = os.path.join(Config.UPLOAD_FOLDER, 'question_papers')
        os.makedirs(qp_dir, exist_ok=True)
        qp_path  = os.path.join(qp_dir, qp_name)
        qp_file.save(qp_path)

    # Run prediction
    info       = SUBJECTS[subject]
    result_data = predict(student_text, info['ideal'], subject, info['max_marks'])

    # Save to DB
    sub = Submission(
        user_id             = g.user.id,
        subject             = subject,
        answer_sheet_path   = answer_path or 'text_input',
        question_paper_path = qp_path
    )
    db.session.add(sub)
    db.session.flush()

    res = Result(
        submission_id    = sub.id,
        extracted_text   = student_text,
        tfidf_score      = result_data['tfidf_score'],
        sbert_score      = result_data['sbert_score'],
        ml_score         = result_data['ml_score'],
        final_score      = result_data['final_score'],
        marks_obtained   = result_data['marks_obtained'],
        max_marks        = result_data['max_marks'],
        grade            = result_data['grade'],
        feedback         = result_data['feedback'],
        missing_keywords = ','.join(result_data['missing_keywords'])
    )
    db.session.add(res)
    db.session.commit()

    return jsonify({'submission_id': sub.id, 'result': res.to_dict()}), 200


@checker_bp.route('/result/<int:sub_id>', methods=['GET'])
@jwt_required
def get_result(sub_id):
    sub = Submission.query.filter_by(id=sub_id, user_id=g.user.id).first()
    if not sub:
        return jsonify({'error': 'Not found'}), 404
    return jsonify(sub.to_dict()), 200
