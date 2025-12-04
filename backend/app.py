from flask import Flask, request, jsonify, session
from models import db, User, Quiz, Question, Submission
from flask_cors import CORS
import os, json

# Serve frontend folder (relative to backend/)
app = Flask(__name__, static_folder='../frontend', static_url_path='/')
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///quiz.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
app.secret_key = os.environ.get('SECRET_KEY', 'dev-secret')
CORS(app, supports_credentials=True)

db.init_app(app)

# ---- Helpers ----
def current_user():
    uid = session.get('user_id')
    if not uid:
        return None
    return User.query.get(uid)

# ---- Auth ----
@app.route('/api/register', methods=['POST'])
def register():
    data = request.json or {}
    # ensure name fallback from email if not provided
    name = data.get('name')
    if not name and data.get('email'):
        name = data['email'].split('@')[0]
    if User.query.filter_by(email=data.get('email')).first():
        return jsonify({'error': 'Email exists'}), 400
    # role must be provided (teacher/student)
    role = data.get('role') or 'student'
    u = User(name=name or '', email=data.get('email'), role=role)
    u.set_password(data.get('password') or '')
    db.session.add(u)
    db.session.commit()
    return jsonify({'message': 'registered'})

@app.route('/api/login', methods=['POST'])
def login():
    data = request.json or {}
    u = User.query.filter_by(email=data.get('email')).first()
    if not u or not u.check_password(data.get('password') or ''):
        return jsonify({'error': 'Invalid credentials'}), 401
    session['user_id'] = u.id
    return jsonify({'message': 'logged in', 'role': u.role, 'user_id': u.id, 'name': u.name})

@app.route('/api/logout', methods=['POST'])
def logout():
    session.clear()
    return jsonify({'message':'logged out'})

# ---- Quiz APIs ----
@app.route('/api/quizzes', methods=['GET'])
def list_quizzes():
    quizzes = Quiz.query.all()
    out = []
    for q in quizzes:
        out.append({
            'id': q.id,
            'title': q.title,
            'teacher': q.teacher.name if q.teacher else "",
            'teacher_id': q.teacher_id,
            'is_active': q.is_active
        })
    return jsonify(out)

@app.route('/api/my_quizzes', methods=['GET'])
def my_quizzes():
    user = current_user()
    if not user or user.role != 'teacher':
        return jsonify({'error':'not permitted'}), 403
    quizzes = Quiz.query.filter_by(teacher_id=user.id).all()
    out = []
    for q in quizzes:
        out.append({
            'id': q.id,
            'title': q.title,
            'teacher': q.teacher.name if q.teacher else "",
            'teacher_id': q.teacher_id,
            'is_active': q.is_active
        })
    return jsonify(out)

@app.route('/api/quizzes', methods=['POST'])
def create_quiz():
    user = current_user()
    if not user or user.role != 'teacher':
        return jsonify({'error':'not permitted'}), 403
    data = request.json or {}
    quiz = Quiz(title=data.get('title',''), teacher_id=user.id)
    db.session.add(quiz); db.session.commit()
    # add questions
    for qq in data.get('questions', []):
        q = Question(quiz_id=quiz.id, text=qq.get('text',''),
                     options=json.dumps(qq.get('options',[])),
                     correct_option=qq.get('correct'))
        db.session.add(q)
    db.session.commit()
    return jsonify({'message':'quiz created','quiz_id':quiz.id})

@app.route('/api/quizzes/<int:quiz_id>/activate', methods=['POST'])
def activate_quiz(quiz_id):
    user = current_user()
    if not user or user.role != 'teacher':
        return jsonify({'error':'not permitted'}), 403
    quiz = Quiz.query.get_or_404(quiz_id)
    if quiz.teacher_id != user.id:
        return jsonify({'error':'not your quiz'}), 403
    quiz.is_active = True
    db.session.commit()
    return jsonify({'message':'activated'})

@app.route('/api/quizzes/<int:quiz_id>/deactivate', methods=['POST'])
def deactivate_quiz(quiz_id):
    user = current_user()
    if not user or user.role != 'teacher':
        return jsonify({'error':'not permitted'}), 403
    quiz = Quiz.query.get_or_404(quiz_id)
    if quiz.teacher_id != user.id:
        return jsonify({'error':'not your quiz'}), 403
    quiz.is_active = False
    db.session.commit()
    return jsonify({'message':'deactivated'})

@app.route('/api/quizzes/<int:quiz_id>', methods=['GET'])
def get_quiz(quiz_id):
    quiz = Quiz.query.get_or_404(quiz_id)
    questions = []
    for q in quiz.questions:
        questions.append({
            'id': q.id, 'text': q.text, 'options': json.loads(q.options or '[]')
            # do NOT send correct_option to students
        })
    return jsonify({'id': quiz.id, 'title': quiz.title, 'questions': questions, 'is_active': quiz.is_active})

@app.route('/api/quizzes/<int:quiz_id>/submit', methods=['POST'])
def submit_quiz(quiz_id):
    user = current_user()
    if not user or user.role != 'student':
        return jsonify({'error':'not permitted'}), 403
    data = request.json or {}
    answers = data.get('answers', {})  # {question_id: selected}
    flags = data.get('flags')  # expected to be an object / dict
    quiz = Quiz.query.get_or_404(quiz_id)
    # Score calculation
    score = 0
    for q in quiz.questions:
        qid = str(q.id)
        if qid in answers and answers[qid] == q.correct_option:
            score += 1
    # store submission with flags (serialize flags to JSON string)
    sub = Submission(quiz_id=quiz.id, student_id=user.id,
                     answers=json.dumps(answers),
                     score=score,
                     flags=json.dumps(flags) if flags is not None else json.dumps({}))
    db.session.add(sub); db.session.commit()
    return jsonify({'message':'submitted','score':score})


@app.route('/api/quizzes/<int:quiz_id>/submissions', methods=['GET'])
def quiz_submissions(quiz_id):
    user = current_user()
    if not user or user.role != 'teacher':
        return jsonify({'error': 'not permitted'}), 403

    quiz = Quiz.query.get_or_404(quiz_id)
    if quiz.teacher_id != user.id:
        return jsonify({'error': 'not your quiz'}), 403

    subs = Submission.query.filter_by(quiz_id=quiz_id).all()
    out = []
    for s in subs:
        out.append({
            'student': s.student.name,
            'score': s.score,
            'submitted_at': s.submitted_at.isoformat(),
            'answers': s.answers,
            'flags': json.loads(s.flags) if s.flags else {}
        })
    return jsonify(out)




# Serve frontend index
@app.route('/')
def index():
    return app.send_static_file('index.html')

if __name__ == '__main__':
    app.run(debug=True)
