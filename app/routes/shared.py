"""Shared routes: search, book detail view."""

from flask import Blueprint, render_template, request

shared_bp = Blueprint('shared', __name__)

@shared_bp.route('/')
def home():
    """Home page"""
    return render_template('base.html')


@shared_bp.route('/search')
def search():
    """Search books by any attribute."""
    query = request.args.get('q', '')
    # TODO: Implement search logic
    results = []
    return render_template('search.html', results=results, query=query)


@shared_bp.route('/book/<isbn>')
def book_detail(isbn):
    """View individual book details."""
    # TODO: Implement book detail logic
    book = None
    return render_template('book_detail.html', book=book)
