import re

from flask import Blueprint, render_template, redirect, url_for, request, flash
from flask_login import login_user, logout_user, login_required, current_user
from werkzeug.security import generate_password_hash, check_password_hash
from sqlalchemy import select, text
from app import db
from app.models import User

auth_bp = Blueprint('auth', __name__)


# Helpers
def _user_by_username(username):
    return db.scalars(select(User).where(User.username == username)).first()


def _user_by_email(email):
    return db.scalars(select(User).where(User.email == email)).first()


# Registration
@auth_bp.route('/signup', methods=['GET', 'POST'])
def signup():
    if current_user.is_authenticated:
        return redirect(url_for('shared.search'))

    if request.method == 'POST':
        username = request.form.get('username', '').strip()
        password = request.form.get('password', '')
        password_confirm = request.form.get('password_confirm', '')
        first_name = request.form.get('first_name', '').strip()
        last_name = request.form.get('last_name', '').strip()
        email = request.form.get('email', '').strip()
        phone = request.form.get('phone', '').strip()
        shipping_address = request.form.get('shipping_address', '').strip()

        if not all([username, password, password_confirm,
                    first_name, last_name, email, phone, shipping_address]):
            flash('All fields are required.', 'error')
            return render_template('auth/signup.html', form=request.form)

        # Same limits as the columns in schema.sql
        if (len(username) > 50 or len(first_name) > 50 or len(last_name) > 50
                or len(email) > 120 or len(shipping_address) > 255):
            flash('One of the fields is too long.', 'error')
            return render_template('auth/signup.html', form=request.form)

        if not re.fullmatch(r'[^@\s]+@[^@\s]+\.[^@\s]+', email):
            flash('Please enter a valid email address.', 'error')
            return render_template('auth/signup.html', form=request.form)

        if not re.fullmatch(r'\+?[0-9]{8,15}', phone):
            flash('Please enter a valid phone number.', 'error')
            return render_template('auth/signup.html', form=request.form)

        if len(password) < 6:
            flash('Password must be at least 6 characters long.', 'error')
            return render_template('auth/signup.html', form=request.form)

        if password != password_confirm:
            flash('Passwords do not match.', 'error')
            return render_template('auth/signup.html', form=request.form)

        if _user_by_username(username):
            flash('Username is already taken.', 'error')
            return render_template('auth/signup.html', form=request.form)

        if _user_by_email(email):
            flash('Email is already registered.', 'error')
            return render_template('auth/signup.html', form=request.form)

        new_user = User(
            username=username,
            password_hash=generate_password_hash(
                password, method='pbkdf2:sha256', salt_length=16
            ),
            first_name=first_name,
            last_name=last_name,
            email=email,
            phone=phone,
            shipping_address=shipping_address,
            role='Customer',
        )
        db.add(new_user)
        db.commit()

        flash('Registration successful. Please log in.', 'success')
        return redirect(url_for('auth.login'))

    return render_template('auth/signup.html')


# Login
@auth_bp.route('/login', methods=['GET', 'POST'])
def login():
    if current_user.is_authenticated:
        if current_user.is_admin():
            return redirect(url_for('admin.dashboard'))
        return redirect(url_for('shared.search'))

    if request.method == 'POST':
        username = request.form.get('username', '').strip()
        password = request.form.get('password', '')
        remember = 'remember_me' in request.form

        if not username or not password:
            flash('Please enter both username and password.', 'warning')
            return render_template('auth/login.html')

        user = _user_by_username(username)

        if user is None:
            flash('Invalid username or password.', 'warning')
            return render_template('auth/login.html')

        stored_hash = user.password_hash
        password_ok = check_password_hash(stored_hash, password)

        if not password_ok:
            flash('Invalid username or password.', 'warning')
            return render_template('auth/login.html')

        login_user(user, remember=remember)
        flash(f'Welcome back, {user.first_name}!', 'success')

        if user.is_admin():
            return redirect(url_for('admin.dashboard'))
        return redirect(url_for('shared.search'))

    return render_template('auth/login.html')


# Logout
@auth_bp.route('/logout', methods=['POST'])
@login_required
def logout():
    username = current_user.username
    # Logging out empties the cart
    db.execute(text("DELETE FROM cart_items WHERE user_id = :user_id"),
               {'user_id': current_user.id})
    db.commit()
    logout_user()
    flash(f'Goodbye, {username}. See you soon!', 'info')
    return redirect(url_for('auth.login'))


# Profile
@auth_bp.route('/profile', methods=['GET', 'POST'])
@login_required
def profile():
    if request.method == 'POST':
        action = request.form.get('action', '')

        if action == 'update_info':
            user = current_user
            first_name = request.form.get('first_name', '').strip()
            last_name = request.form.get('last_name', '').strip()
            email = request.form.get('email', '').strip()
            phone = request.form.get('phone', '').strip()
            shipping_address = request.form.get('shipping_address', '').strip()

            if not all([first_name, last_name, email, phone]):
                flash('Name, email, and phone are required.', 'error')
                return render_template('auth/profile.html', user=user)

            existing = db.scalars(
                select(User).where(
                    User.email == email,
                    User.id != user.id,
                )
            ).first()
            if existing:
                flash('Email is already in use by another account.', 'error')
                return render_template('auth/profile.html', user=user)

            user.first_name = first_name
            user.last_name = last_name
            user.email = email
            user.phone = phone

            if user.is_customer():
                user.shipping_address = shipping_address or None
            else:
                user.shipping_address = None

            db.commit()
            flash('Profile updated successfully.', 'success')
            return redirect(url_for('auth.profile'))

        elif action == 'change_password':
            old_password = request.form.get('old_password', '')
            new_password = request.form.get('new_password', '')
            new_password_confirm = request.form.get('new_password_confirm', '')

            if not all([old_password, new_password, new_password_confirm]):
                flash('All password fields are required.', 'error')
                return render_template('auth/profile.html', user=current_user)

            if not check_password_hash(current_user.password_hash, old_password):
                flash('Current password is incorrect.', 'error')
                return render_template('auth/profile.html', user=current_user)

            if len(new_password) < 6:
                flash('New password must be at least 6 characters long.', 'error')
                return render_template('auth/profile.html', user=current_user)

            if new_password != new_password_confirm:
                flash('New passwords do not match.', 'error')
                return render_template('auth/profile.html', user=current_user)

            current_user.password_hash = generate_password_hash(
                new_password, method='pbkdf2:sha256', salt_length=16
            )
            db.commit()
            flash('Password changed successfully.', 'success')
            return redirect(url_for('auth.profile'))

    return render_template('auth/profile.html', user=current_user)