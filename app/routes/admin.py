"""Admin routes: books, publisher orders, reports."""

import re
from datetime import date

from flask import Blueprint, abort, flash, redirect, render_template, request, url_for
from flask_login import current_user
from sqlalchemy import text
from sqlalchemy.exc import IntegrityError, SQLAlchemyError

from app import db
from app.utils.reports import (
    get_dashboard_stats, get_sales_by_date_range,
    get_top_books_by_category, get_top_customers,
)

CATEGORIES = ['Science', 'Art', 'Religion', 'History', 'Geography']

admin_bp = Blueprint('admin', __name__)


@admin_bp.before_request
def require_admin():
    """Only logged-in admins can open these pages."""
    if not current_user.is_authenticated:
        return redirect(url_for('auth.login'))
    if not current_user.is_admin():
        abort(403)


@admin_bp.route('/')
def dashboard():
    """Show the main numbers and links to every admin page."""
    return render_template('admin/dashboard.html', stats=get_dashboard_stats())


@admin_bp.route('/books')
def books():
    """List all books with their stock."""
    all_books = db.execute(text("""
        SELECT b.isbn, b.title, b.category, b.price,
               b.quantity_in_stock, b.threshold, p.name AS publisher
        FROM books b
        JOIN publishers p ON b.publisher_id = p.publisher_id
        ORDER BY b.title
    """)).mappings().all()
    return render_template('admin/books.html', books=all_books)


@admin_bp.route('/books/add', methods=['GET', 'POST'])
def add_book():
    """Add a new book with its authors."""
    publishers = db.execute(text(
        "SELECT publisher_id, name FROM publishers ORDER BY name"
    )).mappings().all()

    def show_form(error=None):
        if error:
            flash(error, 'error')
        return render_template('admin/add_book.html', form=request.form,
                               publishers=publishers, categories=CATEGORIES)

    if request.method == 'GET':
        return show_form()

    isbn = request.form.get('isbn', '').replace('-', '').strip()
    title = request.form.get('title', '').strip()
    category = request.form.get('category', '')
    publisher_id = request.form.get('publisher_id', type=int)
    year = request.form.get('publication_year', type=int)
    price = request.form.get('price', type=float)
    stock = request.form.get('quantity_in_stock', type=int)
    threshold = request.form.get('threshold', type=int)
    # "Peter Norvig, Stuart Russell" becomes two names
    authors = [a.strip() for a in request.form.get('authors', '').split(',') if a.strip()]

    if not re.fullmatch(r'[0-9]{13}|[0-9]{9}[0-9X]', isbn):
        return show_form('ISBN must be 10 or 13 digits.')
    if not title or len(title) > 200:
        return show_form('Title is required (200 letters at most).')
    if category not in CATEGORIES:
        return show_form('Please choose a category.')
    if publisher_id not in [p['publisher_id'] for p in publishers]:
        return show_form('Please choose a publisher.')
    if year is None or not 1000 <= year <= date.today().year:
        return show_form('Please enter a valid year.')
    if price is None or price <= 0:
        return show_form('Price must be more than 0.')
    if stock is None or stock < 0 or threshold is None or threshold < 0:
        return show_form('Stock and threshold cannot be negative.')
    if not authors or any(' ' not in a for a in authors):
        return show_form('Write each author as First Last, separated by commas.')

    try:
        # save the book
        db.execute(text("""
            INSERT INTO books (isbn, title, publisher_id, publication_year,
                               price, category, quantity_in_stock, threshold)
            VALUES (:isbn, :title, :publisher_id, :year,
                    :price, :category, :stock, :threshold)
        """), {'isbn': isbn, 'title': title, 'publisher_id': publisher_id,
               'year': year, 'price': price, 'category': category,
               'stock': stock, 'threshold': threshold})

        # use each author if they exist, otherwise add them
        author_ids = set()
        for name in authors:
            first, last = name.split(' ', 1)
            names = {'first': first, 'last': last.strip()}
            author_id = db.execute(text("""
                SELECT author_id FROM authors
                WHERE first_name = :first AND last_name = :last LIMIT 1
            """), names).scalar()
            if author_id is None:
                author_id = db.execute(text("""
                    INSERT INTO authors (first_name, last_name)
                    VALUES (:first, :last)
                """), names).lastrowid
            author_ids.add(author_id)

        # link the book to its authors
        for author_id in author_ids:
            db.execute(text("""
                INSERT INTO book_authors (book_isbn, author_id)
                VALUES (:isbn, :author_id)
            """), {'isbn': isbn, 'author_id': author_id})
        db.commit()
    except IntegrityError:
        db.rollback()
        return show_form('A book with this ISBN already exists.')
    except SQLAlchemyError:
        db.rollback()
        return show_form('The book could not be saved.')

    flash(f'"{title}" was added.', 'success')
    return redirect(url_for('admin.books'))


@admin_bp.route('/books/<isbn>/edit', methods=['GET', 'POST'])
def edit_book(isbn):
    """Change the details or stock of a book."""
    book = db.execute(
        text("SELECT * FROM books WHERE isbn = :isbn"), {'isbn': isbn}
    ).mappings().first()
    if book is None:
        abort(404)

    publishers = db.execute(text(
        "SELECT publisher_id, name FROM publishers ORDER BY name"
    )).mappings().all()

    def show_form(form, error=None):
        if error:
            flash(error, 'error')
        return render_template('admin/edit_book.html', isbn=isbn, form=form,
                               publishers=publishers, categories=CATEGORIES)

    if request.method == 'GET':
        return show_form(dict(book))

    title = request.form.get('title', '').strip()
    category = request.form.get('category', '')
    publisher_id = request.form.get('publisher_id', type=int)
    year = request.form.get('publication_year', type=int)
    price = request.form.get('price', type=float)
    stock = request.form.get('quantity_in_stock', type=int)
    threshold = request.form.get('threshold', type=int)

    if not title or len(title) > 200:
        return show_form(request.form, 'Title is required (200 letters at most).')
    if category not in CATEGORIES:
        return show_form(request.form, 'Please choose a category.')
    if publisher_id not in [p['publisher_id'] for p in publishers]:
        return show_form(request.form, 'Please choose a publisher.')
    if year is None or not 1000 <= year <= date.today().year:
        return show_form(request.form, 'Please enter a valid year.')
    if price is None or price <= 0:
        return show_form(request.form, 'Price must be more than 0.')
    if stock is None or stock < 0 or threshold is None or threshold < 0:
        return show_form(request.form, 'Stock and threshold cannot be negative.')

    try:
        db.execute(text("""
            UPDATE books
            SET title = :title, publisher_id = :publisher_id,
                publication_year = :year, price = :price, category = :category,
                quantity_in_stock = :stock, threshold = :threshold
            WHERE isbn = :isbn
        """), {'title': title, 'publisher_id': publisher_id, 'year': year,
               'price': price, 'category': category, 'stock': stock,
               'threshold': threshold, 'isbn': isbn})
        db.commit()
    except SQLAlchemyError:
        db.rollback()
        return show_form(request.form, 'The book could not be saved.')

    flash(f'"{title}" was updated.', 'success')
    return redirect(url_for('admin.books'))


@admin_bp.route('/orders')
def orders():
    """Publisher orders management."""
    # TODO: Implement publisher orders listing
    return render_template('admin/orders.html')


@admin_bp.route('/report/sales')
def report_sales():
    """Books sold and total price between two dates."""
    start = request.args.get('start_date', type=date.fromisoformat)
    end = request.args.get('end_date', type=date.fromisoformat)
    summary, books = None, []

    # the form was sent if the address has a start_date
    if 'start_date' in request.args:
        if start is None or end is None:
            flash('Please choose both dates.', 'error')
        elif start > end:
            flash('The start date must be before the end date.', 'error')
        else:
            summary, books = get_sales_by_date_range(start, end)

    return render_template('admin/report_sales.html', start=start, end=end,
                           summary=summary, books=books)


@admin_bp.route('/report/top-customers')
def report_top_customers():
    """Top 5 customers in the last 3 months."""
    return render_template('admin/report_top_customers.html',
                           customers=get_top_customers())


@admin_bp.route('/report/top-books')
def report_top_books():
    """Top 3 selling books in one category."""
    category = request.args.get('category', '')
    if category not in CATEGORIES:
        category = CATEGORIES[0]
    return render_template('admin/report_top_books.html', category=category,
                           categories=CATEGORIES,
                           books=get_top_books_by_category(category))


@admin_bp.route('/report/book-orders')
def report_book_orders():
    """Order frequency for specific book."""
    # TODO: Implement book orders report query
    return render_template('admin/report_book_orders.html')


@admin_bp.route('/report/pending-orders')
def report_pending_orders():
    """Unconfirmed publisher orders."""
    # TODO: Implement pending orders report query
    return render_template('admin/report_pending_orders.html')
