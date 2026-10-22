from datetime import datetime
from flask_sqlalchemy import SQLAlchemy
from flask_login import UserMixin
from werkzeug.security import generate_password_hash, check_password_hash

from extensions import db


class User(UserMixin, db.Model):
    __tablename__ = 'users'

    id            = db.Column(db.Integer, primary_key=True)
    email         = db.Column(db.String(255), unique=True, nullable=False, index=True)
    password_hash = db.Column(db.String(255), nullable=False)
    created_at    = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)

    orders = db.relationship('Order', backref='user', lazy=True,
                             cascade='all, delete-orphan')

    def set_password(self, password):
        self.password_hash = generate_password_hash(password)

    def check_password(self, password):
        return check_password_hash(self.password_hash, password)

    


class Order(db.Model):
    __tablename__ = 'orders'

    id           = db.Column(db.Integer, primary_key=True)
    user_id      = db.Column(db.Integer, db.ForeignKey('users.id'),
                             nullable=False, index=True)

    season_key   = db.Column(db.String(64))
    skin_lab     = db.Column(db.JSON)
    hair_lab     = db.Column(db.JSON)
    eye_lab      = db.Column(db.JSON)
    undertone    = db.Column(db.String(16))
    lightness    = db.Column(db.String(16))
    contrast     = db.Column(db.String(16))

    status       = db.Column(db.String(16), default='pending', index=True)
    # pending / payment_claimed / paid / rejected

    paid_at      = db.Column(db.DateTime)
    admin_note   = db.Column(db.Text)
    pdf_path     = db.Column(db.String(512))
    email_sent_at = db.Column(db.DateTime)

    # Сколько раз пользователь нажимал «Я оплатил» — максимум 3
    claim_count  = db.Column(db.Integer, default=0, nullable=False)
    last_claim_at = db.Column(db.DateTime)

    created_at   = db.Column(db.DateTime, default=datetime.utcnow, nullable=False,
                             index=True)

    payment_requests = db.relationship('PaymentRequest', backref='order',
                                       lazy=True, cascade='all, delete-orphan')

    def is_paid(self):
        return self.status == 'paid'

    def can_claim(self, limit):
        return self.claim_count < limit


class PaymentRequest(db.Model):
    """Каждое нажатие «Я оплатил» фиксируется отдельно."""
    __tablename__ = 'payment_requests'

    id         = db.Column(db.Integer, primary_key=True)
    order_id   = db.Column(db.Integer, db.ForeignKey('orders.id'),
                           nullable=False, index=True)
    user_id    = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    note       = db.Column(db.Text)      # комментарий от пользователя
    created_at = db.Column(db.DateTime, default=datetime.utcnow,
                           nullable=False, index=True)
    notified   = db.Column(db.Boolean, default=False)  # письмо админу отправлено