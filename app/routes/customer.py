"""Customer routes: cart, checkout, order history.

Profile is handled by auth_bp /profile (unified for Admin and Customer).
"""

from flask import Blueprint, abort, flash, redirect, render_template, request, url_for
from flask_login import current_user
from sqlalchemy import text

from app import db
from app.utils.card import expiry_is_valid
from app.utils.luhn import luhn_check

customer_bp = Blueprint('customer', __name__)


@customer_bp.before_request
def require_customer():
    """Only logged-in customers can open these pages."""
    if not current_user.is_authenticated:
        return redirect(url_for('auth.login'))
    if not current_user.is_customer():
        abort(403)


@customer_bp.route('/cart')
def cart():
    """Show the customer's cart with prices and total."""
    items = db.execute(text("""
        SELECT b.isbn, b.title, b.price, c.quantity,
               b.price * c.quantity AS subtotal
        FROM cart_items c
        JOIN books b ON c.isbn = b.isbn
        WHERE c.user_id = :user_id
    """), {'user_id': current_user.id}).mappings().all()

    total = sum(item['subtotal'] for item in items)
    return render_template('customer/cart.html', items=items, total=total)


@customer_bp.route('/cart/add', methods=['POST'])
def add_to_cart():
    """Add a book to the cart, or increase its quantity."""
    isbn = request.form.get('isbn', '')
    quantity = request.form.get('quantity', type=int)

    if quantity is None or quantity < 1:
        flash('Please enter a valid quantity.', 'error')
        return redirect(url_for('shared.search'))

    stock = db.execute(
        text("SELECT quantity_in_stock FROM books WHERE isbn = :isbn"),
        {'isbn': isbn},
    ).scalar()
    if stock is None:
        abort(404)

    in_cart = db.execute(
        text("SELECT quantity FROM cart_items WHERE user_id = :user_id AND isbn = :isbn"),
        {'user_id': current_user.id, 'isbn': isbn},
    ).scalar() or 0

    if in_cart + quantity > stock:
        flash(f'Only {stock} in stock, and you have {in_cart} in your cart.', 'error')
        return redirect(url_for('shared.book_detail', isbn=isbn))

    db.execute(text("""
        INSERT INTO cart_items (user_id, isbn, quantity)
        VALUES (:user_id, :isbn, :quantity)
        ON DUPLICATE KEY UPDATE quantity = quantity + :quantity
    """), {'user_id': current_user.id, 'isbn': isbn, 'quantity': quantity})
    db.commit()

    flash('Added to your cart.', 'success')
    return redirect(url_for('customer.cart'))


@customer_bp.route('/cart/remove', methods=['POST'])
def remove_from_cart():
    """Remove a book from the customer's cart."""
    isbn = request.form.get('isbn', '')
    db.execute(text("""
        DELETE FROM cart_items
        WHERE user_id = :user_id AND isbn = :isbn
    """), {'user_id': current_user.id, 'isbn': isbn})
    db.commit()

    flash('Removed from your cart.', 'info')
    return redirect(url_for('customer.cart'))


@customer_bp.route('/cart/update', methods=['POST'])
def update_cart():
    """Change the quantity of a book in the cart."""
    isbn = request.form.get('isbn', '')
    quantity = request.form.get('quantity', type=int)

    stock = db.execute(
        text("SELECT quantity_in_stock FROM books WHERE isbn = :isbn"),
        {'isbn': isbn},
    ).scalar()
    if stock is None:
        abort(404)

    if quantity is None or quantity < 1 or quantity > stock:
        flash(f'Please choose a quantity from 1 to {stock}.', 'error')
        return redirect(url_for('customer.cart'))

    db.execute(text("""
        UPDATE cart_items SET quantity = :quantity
        WHERE user_id = :user_id AND isbn = :isbn
    """), {'quantity': quantity, 'user_id': current_user.id, 'isbn': isbn})
    db.commit()

    flash('Cart updated.', 'success')
    return redirect(url_for('customer.cart'))


@customer_bp.route('/checkout', methods=['GET', 'POST'])
def checkout():
    """Check the card, then place the order."""
    if request.method == 'GET':
        return render_template('customer/checkout.html')

    card = request.form.get('card_number', '').replace(' ', '').replace('-', '')
    expiry = request.form.get('expiry', '').strip()

    if not 13 <= len(card) <= 19 or not luhn_check(card):
        flash('Invalid card number.', 'error')
        return redirect(url_for('customer.checkout'))

    if not expiry_is_valid(expiry):
        flash('This card has expired, or the date is wrong.', 'error')
        return redirect(url_for('customer.checkout'))

    # TODO part 2: save the order, reduce stock, empty the cart
    flash('Card is valid.', 'success')
    return redirect(url_for('customer.cart'))


@customer_bp.route('/orders')
def orders():
    """Customer's past order history."""
    # TODO: Implement order history query
    return render_template('customer/orders.html')