"""Customer routes: cart, checkout, order history.

Profile is handled by auth_bp /profile (unified for Admin and Customer).
"""

from flask import Blueprint, abort, flash, redirect, render_template, request, url_for
from flask_login import current_user
from sqlalchemy import select, and_, delete
from sqlalchemy.exc import SQLAlchemyError

from app import db
from app.utils.card import expiry_is_valid
from app.utils.luhn import luhn_check
from app.models import CartItem, CustomerOrder, OrderItem, Book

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
    items = db.execute(
        select(CartItem, Book)
        .join(Book, CartItem.isbn == Book.isbn)
        .where(CartItem.user_id == current_user.id)
    ).all()

    cart_items = [
        {
            'isbn': b.isbn,
            'title': b.title,
            'price': float(b.price),
            'quantity': ci.quantity,
            'subtotal': float(b.price) * ci.quantity,
        }
        for ci, b in items
    ]

    total = sum(item['subtotal'] for item in cart_items)
    return render_template('customer/cart.html', items=cart_items, total=total)


@customer_bp.route('/cart/add', methods=['POST'])
def add_to_cart():
    """Add a book to the cart, or increase its quantity."""
    isbn = request.form.get('isbn', '')
    quantity = request.form.get('quantity', type=int)

    if quantity is None or quantity < 1:
        flash('Please enter a valid quantity.', 'error')
        return redirect(url_for('shared.search'))

    book = db.scalars(
        select(Book.quantity_in_stock).where(Book.isbn == isbn)
    ).first()
    if book is None:
        abort(404)
    stock = book

    in_cart_item = db.scalars(
        select(CartItem).where(
            and_(
                CartItem.user_id == current_user.id,
                CartItem.isbn == isbn,
            )
        )
    ).first()
    in_cart = in_cart_item.quantity if in_cart_item else 0

    if in_cart + quantity > stock:
        flash(f'Only {stock} in stock, and you have {in_cart} in your cart.', 'error')
        return redirect(url_for('shared.book_detail', isbn=isbn))

    if in_cart_item:
        in_cart_item.quantity += quantity
    else:
        db.add(CartItem(
            user_id=current_user.id,
            isbn=isbn,
            quantity=quantity,
        ))
    db.commit()

    flash('Added to your cart.', 'success')
    return redirect(url_for('customer.cart'))


@customer_bp.route('/cart/remove', methods=['POST'])
def remove_from_cart():
    """Remove a book from the customer's cart."""
    isbn = request.form.get('isbn', '')
    db.execute(delete(CartItem).where(and_(CartItem.user_id == current_user.id, CartItem.isbn == isbn)))
    db.commit()

    flash('Removed from your cart.', 'info')
    return redirect(url_for('customer.cart'))


@customer_bp.route('/cart/update', methods=['POST'])
def update_cart():
    """Change the quantity of a book in the cart."""
    isbn = request.form.get('isbn', '')
    quantity = request.form.get('quantity', type=int)

    stock = db.scalars(
        select(Book.quantity_in_stock).where(Book.isbn == isbn)
    ).first()
    if stock is None:
        abort(404)

    if quantity is None or quantity < 1 or quantity > stock:
        flash(f'Please choose a quantity from 1 to {stock}.', 'error')
        return redirect(url_for('customer.cart'))

    cart_item = db.scalars(
        select(CartItem).where(
            and_(
                CartItem.user_id == current_user.id,
                CartItem.isbn == isbn,
            )
        )
    ).first()
    if cart_item is not None:
        cart_item.quantity = quantity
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
        items = db.execute(
            select(CartItem, Book)
            .join(Book, CartItem.isbn == Book.isbn)
            .where(CartItem.user_id == user_id)
            .order_by(Book.isbn)
            .with_for_update()
        ).all()

        if not items:
            db.rollback()
            flash('Your cart is empty.', 'error')
            return redirect(url_for('customer.cart'))

        # make sure there is enough stock
        for ci, b in items:
            if ci.quantity > b.quantity_in_stock:
                db.rollback()
                flash(f"Not enough copies of {b.title} in stock.", 'error')
                return redirect(url_for('customer.cart'))

        # save the order
        total = sum(float(b.price) * ci.quantity for ci, b in items)
        order = CustomerOrder(user_id=user_id, total_price=total)
        db.add(order)
        db.flush()

        for ci, b in items:
            # save each book in the order
            db.add(OrderItem(
                order_id=order.id,
                isbn=b.isbn,
                quantity=ci.quantity,
                unit_price=b.price,
            ))

            # reduce the stock
            b.quantity_in_stock -= ci.quantity

        # empty the cart, then save everything together
        db.execute(delete(CartItem).where(CartItem.user_id == user_id))
        db.commit()
    except SQLAlchemyError:
        db.rollback()
        flash('Something went wrong. Your order was not placed.', 'error')
        return redirect(url_for('customer.cart'))

    flash(f'Order #{order.id} placed. Thank you!', 'success')
    return redirect(url_for('customer.orders'))


@customer_bp.route('/orders')
def orders():
    """Show the customer's past orders, newest first."""
    rows = db.execute(
        select(CustomerOrder, OrderItem, Book)
        .join(OrderItem, CustomerOrder.id == OrderItem.order_id)
        .join(Book, OrderItem.isbn == Book.isbn)
        .where(CustomerOrder.user_id == current_user.id)
        .order_by(CustomerOrder.id.desc())
    ).all()

    # one row per book, so group the rows by order
    my_orders = {}
    for o, i, b in rows:
        if o.id not in my_orders:
            my_orders[o.id] = {
                'id': o.id,
                'date': o.order_date,
                'total': float(o.total_price),
                'books': [],
            }
        my_orders[o.id]['books'].append({
            'isbn': b.isbn,
            'title': b.title,
            'quantity': i.quantity,
            'unit_price': float(i.unit_price),
        })

    return render_template('customer/orders.html', orders=my_orders.values())
