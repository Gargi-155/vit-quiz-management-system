from app import app
from models import db, User

with app.app_context():
    db.create_all()
    # create a sample teacher & student
    if not User.query.filter_by(email='teacher@vit.com').first():
        t = User(name='Prof. A', email='teacher@vit.com', role='teacher')
        t.set_password('teachpass')
        db.session.add(t)
    if not User.query.filter_by(email='student@vit.com').first():
        s = User(name='Student X', email='student@vit.com', role='student')
        s.set_password('studpass')
        db.session.add(s)
    db.session.commit()
    print("DB created and sample users added.")
