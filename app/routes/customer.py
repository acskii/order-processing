"""Customer routes: cart, checkout, order history.

Profile is handled by auth_bp /profile (unified for Admin and Customer).
"""
from sqlalchemy import text

from app import db
from flask import flash, Blueprint, abort, render_template, redirect, url_for, request
from flask_login import current_user

customer_bp = Blueprint('customer', __name__)
@customer_bp.before_request
def require_customer():
    if not current_user.is_authenticated:
        # if not logged in , return to login page
        return redirect(url_for('auth.login'))
    if not current_user.is_customer():
        # if not customer , return forbidden error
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


@customer_bp.route('/checkout', methods=['GET', 'POST'])
def checkout():
    """Checkout form with credit card fields."""
    if request.method == 'POST':
        # TODO: Implement checkout with Luhn validation
        return redirect(url_for('customer.checkout'))
    return render_template('customer/checkout.html')


@customer_bp.route('/orders')
def orders():
    """Customer's past order history."""
    # TODO: Implement order history query
    return render_template('customer/orders.html')
