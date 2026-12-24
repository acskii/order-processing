"""Customer routes: cart, checkout, order history.

Profile is handled by auth_bp /profile (unified for Admin and Customer).
"""

from flask import Blueprint, abort, flash, redirect, render_template, request, url_for
from flask_login import current_user
from sqlalchemy.exc import SQLAlchemyError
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
    """Check the card, then place the order in one transaction."""
    if request.method == 'GET':
        return render_template('customer/checkout.html')

    # check the card
    card = request.form.get('card_number', '').replace(' ', '').replace('-', '')
    expiry = request.form.get('expiry', '').strip()

    if not 13 <= len(card) <= 19 or not luhn_check(card):
        flash('Invalid card number.', 'error')
        return redirect(url_for('customer.checkout'))

    if not expiry_is_valid(expiry):
        flash('This card has expired, or the date is wrong.', 'error')
        return redirect(url_for('customer.checkout'))

    user_id = current_user.id
    try:
        # read the cart and lock these books until we finish
        items = db.execute(text("""
            SELECT b.isbn, b.title, b.price, b.quantity_in_stock, c.quantity
            FROM cart_items c
            JOIN books b ON c.isbn = b.isbn
            WHERE c.user_id = :user_id
            ORDER BY b.isbn
            FOR UPDATE
        """), {'user_id': user_id}).mappings().all()

        if not items:
            db.rollback()
            flash('Your cart is empty.', 'error')
            return redirect(url_for('customer.cart'))

        # make sure there is enough stock
        for item in items:
            if item['quantity'] > item['quantity_in_stock']:
                db.rollback()
                flash(f"Not enough copies of {item['title']} in stock.", 'error')
                return redirect(url_for('customer.cart'))

        # save the order
        total = sum(item['price'] * item['quantity'] for item in items)
        result = db.execute(text("""
            INSERT INTO customer_orders (user_id, total_price)
            VALUES (:user_id, :total)
        """), {'user_id': user_id, 'total': total})
        order_id = result.lastrowid

        for item in items:
            # save each book in the order
            db.execute(text("""
                INSERT INTO order_items (order_id, isbn, quantity, unit_price)
                VALUES (:order_id, :isbn, :quantity, :unit_price)
            """), {'order_id': order_id, 'isbn': item['isbn'],
                   'quantity': item['quantity'], 'unit_price': item['price']})

            # reduce the stock
            db.execute(text("""
                UPDATE books SET quantity_in_stock = quantity_in_stock - :quantity
                WHERE isbn = :isbn
            """), {'quantity': item['quantity'], 'isbn': item['isbn']})

        # empty the cart, then save everything together
        db.execute(text("DELETE FROM cart_items WHERE user_id = :user_id"),
                   {'user_id': user_id})
        db.commit()
    except SQLAlchemyError:
        db.rollback()
        flash('Something went wrong. Your order was not placed.', 'error')
        return redirect(url_for('customer.cart'))

    flash(f'Order #{order_id} placed. Thank you!', 'success')
    return redirect(url_for('customer.orders'))


@customer_bp.route('/orders')
def orders():
    """Show the customer's past orders, newest first."""
    rows = db.execute(text("""
        SELECT o.id, o.order_date, o.total_price,
               i.isbn, b.title, i.quantity, i.unit_price
        FROM customer_orders o
        JOIN order_items i ON o.id = i.order_id
        JOIN books b ON i.isbn = b.isbn
        WHERE o.user_id = :user_id
        ORDER BY o.id DESC
    """), {'user_id': current_user.id}).mappings().all()

    # one row per book, so group the rows by order
    my_orders = {}
    for row in rows:
        if row['id'] not in my_orders:
            my_orders[row['id']] = {
                'id': row['id'],
                'date': row['order_date'],
                'total': row['total_price'],
                'books': [],
            }
        my_orders[row['id']]['books'].append(row)

    return render_template('customer/orders.html', orders=my_orders.values())