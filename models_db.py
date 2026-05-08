from flask_sqlalchemy import SQLAlchemy
from flask_login import UserMixin
from datetime import datetime

db = SQLAlchemy()

class User(UserMixin, db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(150), unique=True, nullable=False)
    password_hash = db.Column(db.String(200), nullable=False)
    role = db.Column(db.String(20), nullable=False, default='farmer')  # farmer, officer, admin

class FarmerFeedback(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    farmer_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    subject = db.Column(db.String(200), nullable=False)
    message = db.Column(db.Text, nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.now)
    is_read = db.Column(db.Boolean, default=False)
    admin_response = db.Column(db.Text, nullable=True)

    farmer = db.relationship('User', backref=db.backref('feedbacks', lazy=True))

class Idea(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(200), nullable=False)
    content = db.Column(db.Text, nullable=True)
    author_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=True)
    created_at = db.Column(db.DateTime, default=datetime.now)
    
    author = db.relationship('User', backref=db.backref('ideas', lazy=True))
    
    # New fields for detailed idea submission
    problem = db.Column(db.Text, nullable=True)
    solution = db.Column(db.Text, nullable=True)
    components = db.Column(db.Text, nullable=True)
    specifications = db.Column(db.Text, nullable=True)
    tags = db.Column(db.String(200), nullable=True)
    how_it_works = db.Column(db.Text, nullable=True)
    youtube_link = db.Column(db.String(200), nullable=True)
    image_path = db.Column(db.String(200), nullable=True)
    status = db.Column(db.String(50), default='pending')  # pending, admin_approved, final_approved

    def to_dict(self):
        return {
            'id': self.id,
            'title': self.title,
            'problem': self.problem,
            'solution': self.solution,
            'components': self.components,
            'specifications': self.specifications,
            'tags': self.tags,
            'how_it_works': self.how_it_works,
            'youtube_link': self.youtube_link,
            'image_path': self.image_path,
            'status': self.status,
            'author': self.author.username if self.author else 'Unknown',
            'created_at': self.created_at.strftime('%Y-%m-%d')
        }
