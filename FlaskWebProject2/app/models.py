from app import db
from flask_login import UserMixin
from datetime import datetime
from werkzeug.security import generate_password_hash, check_password_hash


class User(UserMixin, db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(50), unique=True, nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password_hash = db.Column(db.String(255), nullable=False)

    # Методы для безопасного хранения пароля
    def set_password(self, password):
        self.password_hash = generate_password_hash(password)

    def check_password(self, password):
        return check_password_hash(self.password_hash, password)


class Vibe(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(200), nullable=False)
    text = db.Column(db.Text, nullable=True)  # Текст (если есть)
    image_url = db.Column(db.String(500), nullable=True)  # Ссылка на картинку
    video_url = db.Column(db.String(500), nullable=True)  # Ссылка на видео (например, YouTube embed)
    category = db.Column(db.String(50), default='Интересное')  # Тег: Наука, История, Факты
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

# Таблица для сохранения понравившегося контента (Связь Юзер-Вайб)
class SavedVibe(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    vibe_id = db.Column(db.Integer, db.ForeignKey('vibe.id'), nullable=False)
    saved_at = db.Column(db.DateTime, default=datetime.utcnow)

    user = db.relationship('User', backref='saved_vibes')
    vibe = db.relationship('Vibe')