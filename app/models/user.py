from app.extensions import db
from flask_login import UserMixin
import bcrypt

class User(UserMixin, db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    lastfm_session_key = db.Column(db.String(200), nullable=True)

    def __repr__(self):
        return f'<User {self.username}>'