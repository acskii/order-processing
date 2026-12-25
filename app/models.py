"""SQLAlchemy ORM models for the Bookstore application."""

from sqlalchemy.orm import DeclarativeBase, relationship
from sqlalchemy import (
    Column, String, DateTime, Integer, Numeric, SmallInteger,
    ForeignKey, func,
)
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
    updated_at = Column(
        DateTime, server_default=func.now(), onupdate=func.now(), nullable=False
    )

    orders = relationship('CustomerOrder', back_populates='user')

    def __repr__(self):
        return f'<User {self.username} ({self.role})>'

    def is_admin(self):
        return self.role == 'Admin'

    def is_customer(self):
        return self.role == 'Customer'

    def check_password(self, password):
        return check_password_hash(self.password_hash, password)


class Publisher(Base):
    __tablename__ = 'publishers'

    publisher_id = Column(Integer, primary_key=True, autoincrement=True)
    name = Column(String(100), unique=True, nullable=False)
    address = Column(String(255), nullable=False)
    phone = Column(String(25), nullable=False)

    books = relationship('Book', back_populates='publisher')

    def __repr__(self):
        return f'<Publisher {self.name}>'


class Author(Base):
    __tablename__ = 'authors'

    author_id = Column(Integer, primary_key=True, autoincrement=True)
    first_name = Column(String(50), nullable=False)
    last_name = Column(String(50), nullable=False)

    books = relationship('BookAuthor', back_populates='author')

    def __repr__(self):
        return f'<Author {self.first_name} {self.last_name}>'

    def full_name(self):
        return f'{self.first_name} {self.last_name}'


class Book(Base):
    __tablename__ = 'books'

    isbn = Column(String(13), primary_key=True)
    title = Column(String(200), nullable=False)
    publisher_id = Column(
        Integer,
        ForeignKey('publishers.publisher_id', ondelete='RESTRICT'),
        nullable=False,
    )
    publication_year = Column(SmallInteger, nullable=False)
    price = Column(Numeric(8, 2), nullable=False)
    category = Column(String(20), nullable=False)
    quantity_in_stock = Column(Integer, nullable=False, default=0)
    threshold = Column(Integer, nullable=False, default=5)

    publisher = relationship('Publisher', back_populates='books')
    authors = relationship(
        'BookAuthor',
        back_populates='book',
        cascade='all, delete-orphan',
    )
    order_items = relationship('OrderItem', back_populates='book')
    publisher_orders = relationship('PublisherOrder', back_populates='book')
    
    def __repr__(self):
        return f'<Book {self.isbn} - {self.title}>'

    def author_names(self):
        return [ba.author.full_name() for ba in self.authors]

    def is_low_stock(self):
        return 0 < self.quantity_in_stock <= self.threshold

    def is_out_of_stock(self):
        return self.quantity_in_stock == 0


class BookAuthor(Base):
    """Junction table for the many-to-many book-author relationship."""

    __tablename__ = 'book_authors'

    book_isbn = Column(
        String(13),
        ForeignKey('books.isbn', ondelete='CASCADE'),
        primary_key=True,
    )
    author_id = Column(
        Integer,
        ForeignKey('authors.author_id', ondelete='CASCADE'),
        primary_key=True,
    )

    book = relationship('Book', back_populates='authors')
    author = relationship('Author', back_populates='books')


class CartItem(Base):
    """A book in a customer's shopping cart."""

    __tablename__ = 'cart_items'

    user_id = Column(
        Integer,
        ForeignKey('users.id', ondelete='CASCADE'),
        primary_key=True,
    )
    isbn = Column(
        String(13),
        ForeignKey('books.isbn', ondelete='CASCADE'),
        primary_key=True,
    )
    quantity = Column(Integer, nullable=False)

    user = relationship('User')
    book = relationship('Book')


class CustomerOrder(Base):
    """A completed customer order."""

    __tablename__ = 'customer_orders'

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer, ForeignKey('users.id'), nullable=False)
    order_date = Column(
        DateTime, server_default=func.now(), nullable=False
    )
    total_price = Column(Numeric(10, 2), nullable=False)

    user = relationship('User', back_populates='orders')
    items = relationship('OrderItem', back_populates='order')


class OrderItem(Base):
    """A single line item within a customer order."""

    __tablename__ = 'order_items'

    order_id = Column(
        Integer,
        ForeignKey('customer_orders.id'),
        primary_key=True,
    )
    isbn = Column(
        String(13),
        ForeignKey('books.isbn'),
        primary_key=True,
    )
    quantity = Column(Integer, nullable=False)
    unit_price = Column(Numeric(8, 2), nullable=False)

    order = relationship('CustomerOrder', back_populates='items')
    book = relationship('Book', back_populates='order_items')


class PublisherOrder(Base):
    """A restock order sent to a publisher when stock runs low."""

    __tablename__ = 'publisher_orders'

    id = Column(Integer, primary_key=True, autoincrement=True)
    isbn = Column(
        String(13),
        ForeignKey('books.isbn', ondelete='RESTRICT', onupdate='CASCADE'),
        nullable=False,
    )
    quantity = Column(Integer, nullable=False)
    order_date = Column(DateTime, server_default=func.now(), nullable=False)
    status = Column(String(20), nullable=False, default='pending')

    book = relationship('Book', back_populates='publisher_orders')

    def __repr__(self):
        return f'<PublisherOrder #{self.id} {self.isbn} ({self.status})>'

    def is_pending(self):
        return self.status == 'pending'