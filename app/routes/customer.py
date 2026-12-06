"""Customer routes: cart, checkout, order history, profile."""

from flask import Blueprint, render_template, redirect, url_for, flash, request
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
        flash('Checkout functionality not yet implemented.', 'warning')
        return redirect(url_for('customer.checkout'))
    return render_template('customer/checkout.html')


@customer_bp.route('/orders')
@login_required
def orders():
    """Customer's past order history."""
    # TODO: Implement order history query
    return render_template('customer/orders.html')


@customer_bp.route('/profile', methods=['GET', 'POST'])
@login_required
def profile():
    """Edit personal info and password."""
    if request.method == 'POST':
        # TODO: Implement profile update
        flash('Profile update not yet implemented.', 'warning')
        return redirect(url_for('customer.profile'))
    return render_template('customer/profile.html')
