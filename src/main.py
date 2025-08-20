import os
import json
from datetime import datetime
from flask import Flask, render_template, session, request, jsonify, redirect, url_for
from flask_sqlalchemy import SQLAlchemy
from models import db
from routes.main import main_bp
from routes.api import api_bp
from models.scene import ChatMessage
from models.user import User
from utils.markdown_utils import render_markdown_basic

app = Flask(__name__)
app.config["SECRET_KEY"] = os.urandom(24)
app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///metamind.db"
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False
db.init_app(app)
app.register_blueprint(main_bp)
app.register_blueprint(api_bp)

@app.template_filter("markdown")
def markdown_filter(text):
    return render_markdown_basic(text)

with app.app_context():
    db.create_all()

@app.context_processor
def inject_user():
    user = None
    if "user_id" in session:
        user = db.session.get(User, session["user_id"])
    return dict(user=user)

@app.route("/")
def index():
    if "user_id" not in session:
        return redirect(url_for("login"))
    user = db.session.get(User, session["user_id"])
    if not user:
        session.pop("user_id", None)
        return redirect(url_for("login"))
    return redirect(url_for("dashboard"))

if __name__ == "__main__":
    app.run(debug=True, host="0.0.0.0")
