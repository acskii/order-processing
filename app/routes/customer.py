"""Customer routes: cart, checkout, order history.

Profile is handled by auth_bp /profile (unified for Admin and Customer).
"""

from flask import Blueprint, abort, render_template, redirect, url_for, request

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
