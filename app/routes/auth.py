"""Authentication routes: login, signup, logout."""

from flask import Blueprint, render_template, redirect, url_for
# from flask_login import login_user, logout_user, login_required, current_user

auth_bp = Blueprint('auth', __name__)

@auth_bp.route('/login', methods=['GET', 'POST'])
def login():
    # TODO: Implement functionality
    return render_template('auth/login.html')

@auth_bp.route('/signup', methods=['GET', 'POST'])
def signup():
    # TODO: Implement functionality
    return render_template('auth/signup.html')

@auth_bp.route('/logout')
# @login_required
def logout():
    # TODO: Implement functionality
    return redirect(url_for('auth.login'))
