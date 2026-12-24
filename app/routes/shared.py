"""Shared routes: search and book detail view."""

from flask import Blueprint, abort, render_template, request
from sqlalchemy import select, func, or_

from app import db
from app.models import Book, Publisher, Author, BookAuthor

shared_bp = Blueprint('shared', __name__)


# Helpers
def _author_names_column():
    full_name = func.concat(
        func.coalesce(Author.first_name, ''),
        ' ',
        func.coalesce(Author.last_name, ''),
    )
    return func.group_concat(full_name).label('author_names')


def _base_book_query():
    return (
        select(
            Book,
            _author_names_column(),
            func.max(Publisher.name).label('publisher_name'),
        )
        .outerjoin(BookAuthor, Book.isbn == BookAuthor.book_isbn)
        .outerjoin(Author, BookAuthor.author_id == Author.author_id)
        .outerjoin(Publisher, Book.publisher_id == Publisher.publisher_id)
        .group_by(Book.isbn)
    )


def _row_to_dict(row):
    return {
        'book': row['Book'],
        'author_names': (
            [n for n in row['author_names'].split(',') if n]
            if row['author_names'] else []
        ),
        'publisher_name': row['publisher_name'],
    }


# Home
@shared_bp.route('/')
def home():
    """Show up to 5 books from each category on a shelf."""
    books = db.scalars(select(Book).order_by(Book.category, Book.title)).all()
    shelf = {}
    for book in books:
        row = shelf.setdefault(book.category, [])
        if len(row) < 5:
            row.append(book)
    return render_template('home.html', shelf=shelf)


# Search
@shared_bp.route('/search')
def search():
    """
    Search books by ISBN, title, category, author name, or publisher name.

    Query parameters (all optional):
        q          - free-text matched against title
        isbn       - exact ISBN match
        category   - exact category match
        author     - author first or last name partial match
        publisher  - publisher name partial match
    """
    q = request.args.get('q', '').strip()
    isbn = request.args.get('isbn', '').strip()
    category = request.args.get('category', '').strip()
    author = request.args.get('author', '').strip()
    publisher = request.args.get('publisher', '').strip()

    # with no filters, every book is shown
    query = _base_book_query()

    if isbn:
        query = query.where(Book.isbn == isbn)

    if q:
        query = query.where(Book.title.ilike(f'%{q}%'))

    if category:
        query = query.where(Book.category == category)

    if author:
        author_isbns = (
            select(BookAuthor.book_isbn)
            .join(Author, BookAuthor.author_id == Author.author_id)
            .where(or_(
                Author.first_name.ilike(f'%{author}%'),
                Author.last_name.ilike(f'%{author}%'),
            ))
        )
        query = query.where(Book.isbn.in_(author_isbns))

    if publisher:
        query = query.where(Publisher.name.ilike(f'%{publisher}%'))

    query = query.order_by(Book.title.asc(), Book.isbn.asc())

    rows = db.execute(query).mappings().all()
    results = [_row_to_dict(r) for r in rows]

    # Categories dropdown
    categories = ['Science', 'Art', 'Religion', 'History', 'Geography']

    return render_template(
        'search.html',
        results=results,
        query=q,
        isbn=isbn,
        category=category,
        author=author,
        publisher=publisher,
        categories=categories,
    )


# Book detail
@shared_bp.route('/book/<isbn>')
def book_detail(isbn):
    query = _base_book_query().where(Book.isbn == isbn)
    row = db.execute(query).mappings().first()

    if row is None:
        abort(404)

    data = _row_to_dict(row)
    return render_template(
        'book_detail.html',
        book=data['book'],
        author_names=data['author_names'],
        publisher_name=data['publisher_name'],
    )
