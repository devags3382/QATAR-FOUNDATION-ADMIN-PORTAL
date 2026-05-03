from flask_sqlalchemy import SQLAlchemy
from flask_login import UserMixin
from werkzeug.security import generate_password_hash, check_password_hash

db = SQLAlchemy()

class Admin(UserMixin, db.Model):
    __tablename__ = 'admins'
    
    id = db.Column(db.Integer, primary_key=True)
    full_name = db.Column(db.String(100), nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password_hash = db.Column(db.String(256), nullable=False)
    
    # Relationship to Opportunity
    opportunities = db.relationship('Opportunity', backref='admin', lazy=True)

    def set_password(self, password):
        self.password_hash = generate_password_hash(password)

    def check_password(self, password):
        return check_password_hash(self.password_hash, password)

class Opportunity(db.Model):
    __tablename__ = 'opportunities'
    
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(200), nullable=False)
    duration = db.Column(db.String(100))
    start_date = db.Column(db.String(50))  # Can be db.Date, string used for simplicity matching front-end
    description = db.Column(db.Text)
    skills = db.Column(db.String(255))
    category = db.Column(db.String(100))
    future_opportunities = db.Column(db.Text)
    max_applicants = db.Column(db.Integer)
    
    # Foreign Key linking to Admin
    admin_id = db.Column(db.Integer, db.ForeignKey('admins.id'), nullable=False)
