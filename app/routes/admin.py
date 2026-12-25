"""Admin routes: books, publisher orders, reports."""

import re
from datetime import date

from flask import Blueprint, abort, flash, redirect, render_template, request, url_for
from flask_login import current_user
from sqlalchemy import case, select
from sqlalchemy.exc import IntegrityError, SQLAlchemyError

from app import db
from app.utils.reports import (
    get_book_orders, get_dashboard_stats, get_pending_orders,
    get_sales_by_date_range, get_top_books_by_category, get_top_customers,
)
from app.models import Book, Publisher, Author, BookAuthor, PublisherOrder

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
    results = db.execute(
        select(Book, Publisher.name)
        .join(Publisher)
        .order_by(Book.title)
    ).all()
    books_list = [
        {
            'isbn': b.isbn,
            'title': b.title,
            'category': b.category,
            'price': float(b.price),
            'quantity_in_stock': b.quantity_in_stock,
            'threshold': b.threshold,
            'publisher': pub,
        }
        for b, pub in results
    ]
    return render_template('admin/books.html', books=books_list)


@admin_bp.route('/books/add', methods=['GET', 'POST'])
def add_book():
    """Add a new book with its authors."""
    publishers = db.scalars(
        select(Publisher).order_by(Publisher.name)
    ).all()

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
    if publisher_id not in [p.publisher_id for p in publishers]:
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
        new_book = Book(
            isbn=isbn,
            title=title,
            publisher_id=publisher_id,
            publication_year=year,
            price=price,
            category=category,
            quantity_in_stock=stock,
            threshold=threshold,
        )
        db.add(new_book)
        db.flush()

        # use each author if they exist, otherwise add them
        for name in dict.fromkeys(authors):
            first, last = name.split(' ', 1)
            last = last.strip()
            author = db.scalars(
                select(Author).where(
                    Author.first_name == first,
                    Author.last_name == last,
                )
            ).first()
            if author is None:
                author = Author(first_name=first, last_name=last)
                db.add(author)
                db.flush()
            db.add(BookAuthor(book_isbn=isbn, author_id=author.author_id))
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
    book = db.scalars(select(Book).where(Book.isbn == isbn)).first()
    if book is None:
        abort(404)

    publishers = db.scalars(
        select(Publisher).order_by(Publisher.name)
    ).all()

    def show_form(form, error=None):
        if error:
            flash(error, 'error')
        return render_template('admin/edit_book.html', isbn=isbn, form=form,
                               publishers=publishers, categories=CATEGORIES)

    if request.method == 'GET':
        return show_form({
            'isbn': book.isbn,
            'title': book.title,
            'category': book.category,
            'publisher_id': book.publisher_id,
            'publication_year': book.publication_year,
            'price': float(book.price),
            'quantity_in_stock': book.quantity_in_stock,
            'threshold': book.threshold,
        })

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
    if publisher_id not in [p.publisher_id for p in publishers]:
        return show_form(request.form, 'Please choose a publisher.')
    if year is None or not 1000 <= year <= date.today().year:
        return show_form(request.form, 'Please enter a valid year.')
    if price is None or price <= 0:
        return show_form(request.form, 'Price must be more than 0.')
    if stock is None or stock < 0 or threshold is None or threshold < 0:
        return show_form(request.form, 'Stock and threshold cannot be negative.')

    try:
        book.title = title
        book.publisher_id = publisher_id
        book.publication_year = year
        book.price = price
        book.category = category
        book.quantity_in_stock = stock
        book.threshold = threshold
        db.commit()
    except SQLAlchemyError:
        db.rollback()
        return show_form(request.form, 'The book could not be saved.')

    flash(f'"{title}" was updated.', 'success')
    return redirect(url_for('admin.books'))


@admin_bp.route('/orders')
def orders():
    """Publisher orders management — pending first, then confirmed."""
    results = db.execute(
        select(PublisherOrder, Book.title)
        .join(Book, PublisherOrder.isbn == Book.isbn)
        .order_by(
            case((PublisherOrder.status == 'pending', 0), else_=1),
            PublisherOrder.order_date.desc(),
        )
    ).all()
    orders_list = [
        {
            'id': o.id,
            'isbn': o.isbn,
            'title': title,
            'quantity': o.quantity,
            'order_date': o.order_date,
            'status': o.status,
        }
        for o, title in results
    ]
    return render_template('admin/orders.html', orders=orders_list)


@admin_bp.route('/orders/<int:order_id>/confirm', methods=['POST'])
def confirm_order(order_id):
    """Mark a pending order as confirmed and add its quantity to the book's stock."""
    order = db.scalars(
        select(PublisherOrder)
        .where(PublisherOrder.id == order_id)
        .with_for_update()
    ).first()
    if order is None:
        abort(404)
    if order.status != 'pending':
        flash('This order is already confirmed.', 'error')
        return redirect(url_for('admin.orders'))

    book = db.scalars(
        select(Book).where(Book.isbn == order.isbn).with_for_update()
    ).first()
    if book is None:
        abort(404)

    try:
        book.quantity_in_stock += order.quantity
        order.status = 'confirmed'
        db.commit()
    except SQLAlchemyError:
        db.rollback()
        flash('The order could not be confirmed.', 'error')
        return redirect(url_for('admin.orders'))

    flash(f'Order #{order.id} confirmed — {order.quantity} copies added to stock.', 'success')
    return redirect(url_for('admin.orders'))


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
    """How many times one book was ordered from its publisher."""
    books = db.scalars(select(Book).order_by(Book.title)).all()
    isbn = request.args.get('isbn', '')
    book = next((b for b in books if b.isbn == isbn), None)
    if isbn and book is None:
        flash('Please choose a book from the list.', 'error')
    return render_template('admin/report_book_orders.html', books=books, book=book,
                           orders=get_book_orders(book.isbn) if book else [])


@admin_bp.route('/report/pending-orders')
def report_pending_orders():
    """Unconfirmed publisher orders."""
    return render_template('admin/report_pending_orders.html',
                           orders=get_pending_orders())
