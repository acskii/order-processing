"""Authentication routes: login, signup, logout."""

from flask import Blueprint, render_template, redirect, url_for, flash, request
from flask_login import login_user, logout_user, login_required, current_user

auth_bp = Blueprint('auth', __name__)


@auth_bp.route('/login', methods=['GET', 'POST'])
def login():
    """Admin and customer login page."""
    if current_user.is_authenticated:
        return redirect(url_for('admin.dashboard') if hasattr(current_user, 'admin_id') else url_for('customer.cart'))

    if request.method == 'POST':
        # TODO: Implement login logic with authentication
        flash('Login functionality not yet implemented.', 'warning')
        return redirect(url_for('auth.login'))

    return render_template('auth/login.html')


@auth_bp.route('/signup', methods=['GET', 'POST'])
def signup():
    """Customer registration page."""
    if current_user.is_authenticated:
        return redirect(url_for('customer.cart'))

    if request.method == 'POST':
        # TODO: Implement signup logic with password hashing
        flash('Signup functionality not yet implemented.', 'warning')
        return redirect(url_for('auth.signup'))

    return render_template('auth/signup.html')


@auth_bp.route('/logout')
@login_required
def logout():
    """Logout route."""
    logout_user()
    flash('You have been logged out.', 'info')
    return redirect(url_for('auth.login'))
