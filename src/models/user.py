from models import db
from datetime import datetime


class User(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(100), unique=True)
    company_name = db.Column(db.String(100))
    use_case = db.Column(db.String(100))
    user_type = db.Column(db.String(20))
    setup_completed = db.Column(db.Boolean, default=False)
    theme = db.Column(db.String(20), default="light")
    notifications_new_message = db.Column(db.Boolean, default=True)
    notifications_updates = db.Column(db.Boolean, default=True)
    notifications_tips = db.Column(db.Boolean, default=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    last_login = db.Column(db.DateTime, default=datetime.utcnow)
    scenes = db.relationship(
        "Scene", backref="user", lazy=True, cascade="all, delete-orphan"
    )

    def __repr__(self):
        return f"<User {self.id}: {self.username}>"
