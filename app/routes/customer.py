"""Customer routes: cart, checkout, order history.

Profile is handled by auth_bp /profile (unified for Admin and Customer).
"""
from sqlalchemy import text

from app import db
from flask import Blueprint, abort, render_template, redirect, url_for, request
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
