"""SQLAlchemy ORM models for the Bookstore application."""

from sqlalchemy.orm import DeclarativeBase
from sqlalchemy import Column, String, DateTime, Integer, func
from flask_login import UserMixin
from werkzeug.security import check_password_hash

class Base(DeclarativeBase):
    pass

class User(UserMixin, Base):
    __tablename__ = 'users'

    id = Column(Integer, primary_key=True, autoincrement=True)
    username = Column(String(64), unique=True, nullable=False, index=True)
    password_hash = Column(String(255), nullable=False)
    first_name = Column(String(64), nullable=False)
    last_name = Column(String(64), nullable=False)
    email = Column(String(128), unique=True, nullable=False, index=True)
    phone = Column(String(32), nullable=False)
    shipping_address = Column(String(512), nullable=True)
    role = Column(String(16), nullable=False, default='Customer')
    created_at = Column(DateTime, server_default=func.now(), nullable=False)
    updated_at = Column(DateTime, server_default=func.now(), onupdate=func.now(), nullable=False)

    def __repr__(self):
        return f'<User {self.username} ({self.role})>'

    def is_admin(self):
        """Check if this user has admin privileges."""
        return self.role == 'Admin'

    def is_customer(self):
        """Check if this user is a customer."""
        return self.role == 'Customer'

    def check_password(self, password):
        return check_password_hash(self.password_hash, password)