from models import db
from datetime import datetime


class Scene(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    tags = db.Column(db.String(200))
    description = db.Column(db.Text)
    reply_example = db.Column(db.Text)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(
        db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow
    )
    user_id = db.Column(db.Integer, db.ForeignKey("user.id"))
    messages = db.relationship(
        "ChatMessage", backref="scene", lazy=True, cascade="all, delete-orphan"
    )

    def __repr__(self):
        return f"<Scene {self.id}: {self.name}>"


class ChatMessage(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    scene_id = db.Column(db.Integer, db.ForeignKey("scene.id"), nullable=False)
    sender_type = db.Column(db.String(10), nullable=False)
    content = db.Column(db.Text, nullable=False)
    timestamp = db.Column(db.DateTime, default=datetime.utcnow)
    processing_details = db.Column(db.JSON)

    def __repr__(self):
        return f"<ChatMessage {self.id}: {self.sender_type}>"
