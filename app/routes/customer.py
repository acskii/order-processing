"""Customer routes: cart, checkout, order history.

Profile is handled by auth_bp /profile (unified for Admin and Customer).
"""

from flask import Blueprint, render_template, redirect, url_for, request
from flask_login import login_required, current_user

customer_bp = Blueprint('customer', __name__)


@customer_bp.route('/cart')
@login_required
def cart():
    """Shopping cart display."""
    # TODO: Implement cart logic
    return render_template('customer/cart.html')


@customer_bp.route('/checkout', methods=['GET', 'POST'])
@login_required
def checkout():
    """Checkout form with credit card fields."""
    if request.method == 'POST':
        # TODO: Implement checkout with Luhn validation
        return redirect(url_for('customer.checkout'))
    return render_template('customer/checkout.html')


@customer_bp.route('/orders')
@login_required
def orders():
    """Customer's past order history."""
    # TODO: Implement order history query
    return render_template('customer/orders.html')
