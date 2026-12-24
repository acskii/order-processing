from flask import Blueprint, abort, redirect, render_template, url_for
from flask_login import current_user
"""Admin routes"""

from flask import Blueprint, render_template
# from flask_login import login_required, current_user

admin_bp = Blueprint('admin', __name__)

@admin_bp.before_request
def require_admin():
    """Only logged-in admins can open these pages."""
    if not current_user.is_authenticated:
        return redirect(url_for('auth.login'))
    if not current_user.is_admin():
        abort(403)


@admin_bp.route('/')
# @login_required
def dashboard():
    """Admin overview dashboard."""
    # TODO: Implement dashboard with summary stats
    return render_template('admin/dashboard.html')


@admin_bp.route('/books')
# @login_required
def books():
    """Book listing and management."""
    # TODO: Implement book listing
    return render_template('admin/books.html')


@admin_bp.route('/orders')
# @login_required
def orders():
    """Publisher orders management."""
    # TODO: Implement publisher orders listing
    return render_template('admin/orders.html')


@admin_bp.route('/report/sales')
# @login_required
def report_sales():
    """Total sales by date range."""
    # TODO: Implement sales report query
    return render_template('admin/report_sales.html')


@admin_bp.route('/report/top-customers')
# @login_required
def report_top_customers():
    """Top 5 customers by total spending."""
    # TODO: Implement top customers report query
    return render_template('admin/report_top_customers.html')


@admin_bp.route('/report/top-books')
# @login_required
def report_top_books():
    """Top 3 books by category."""
    # TODO: Implement top books report query
    return render_template('admin/report_top_books.html')


@admin_bp.route('/report/book-orders')
# @login_required
def report_book_orders():
    """Order frequency for specific book."""
    # TODO: Implement book orders report query
    return render_template('admin/report_book_orders.html')


@admin_bp.route('/report/pending-orders')
# @login_required
def report_pending_orders():
    """Unconfirmed publisher orders."""
    # TODO: Implement pending orders report query
    return render_template('admin/report_pending_orders.html')
