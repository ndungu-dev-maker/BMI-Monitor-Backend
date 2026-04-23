from flask_sqlalchemy import SQLAlchemy

db = SQLAlchemy()

# User Table

class User(db.Model):

    id = db.Column(db.Integer, primary_key=True)

    email = db.Column(
        db.String(120),
        unique=True,
        nullable=False
    )

    password = db.Column(
        db.String(200),
        nullable=False
    )

    height = db.Column(
        db.Float,
        nullable=True
    )

# Measurement Table

class Measurement(db.Model):

    id = db.Column(
        db.Integer,
        primary_key=True
    )

    user_id = db.Column(
        db.Integer,
        db.ForeignKey('user.id'),
        nullable=False
    )

    weight = db.Column(
        db.Float,
        nullable=False
    )

    bmi = db.Column(
        db.Float,
        nullable=False
    )

    date = db.Column(
        db.String(20),
        nullable=False
    )
