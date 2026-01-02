from flask_sqlalchemy import SQLAlchemy
from datetime import datetime

db = SQLAlchemy()

class User(db.Model):
    __tablename__ = 'users'
    
    id = db.Column(db.Integer, primary_key=True)
    email = db.Column(db.String(255), unique=True, nullable=False)
    password_hash = db.Column(db.String(255), nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    game_progress = db.relationship('GameProgress', backref='user', lazy=True, cascade='all, delete-orphan')
    completed_levels = db.relationship('CompletedLevel', backref='user', lazy=True, cascade='all, delete-orphan')

    def __repr__(self):
        return f'<User {self.email}>'


class GameProgress(db.Model):
    __tablename__ = 'game_progress'
    
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    level = db.Column(db.String(50), nullable=False)
    puzzle_state = db.Column(db.Text, nullable=False)  # JSON string of current grid
    solution_state = db.Column(db.Text, nullable=False)  # JSON string of solution
    initial_state = db.Column(db.Text, nullable=False)  # JSON string of initial puzzle
    time_spent = db.Column(db.Integer, default=0)  # seconds
    last_updated = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    __table_args__ = (db.UniqueConstraint('user_id', 'level', name='unique_user_level'),)

    def __repr__(self):
        return f'<GameProgress user_id={self.user_id} level={self.level}>'


class CompletedLevel(db.Model):
    __tablename__ = 'completed_levels'
    
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    level = db.Column(db.String(50), nullable=False)
    completion_time = db.Column(db.Integer, nullable=False)  # seconds
    completed_at = db.Column(db.DateTime, default=datetime.utcnow)

    def __repr__(self):
        return f'<CompletedLevel user_id={self.user_id} level={self.level}>'
