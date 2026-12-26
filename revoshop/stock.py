"""Keep product stock in step with orders.

Products are always locked in id order, so two simultaneous requests can
neither sell the same last item twice nor wait for each other forever.
"""
from flask import abort

from revoshop.extensions import db
from revoshop.models import OrderItem, Product


def lock_products(product_ids):
    products = db.session.scalars(
        db.select(Product)
        .where(Product.id.in_(product_ids))
        .order_by(Product.id)
        .with_for_update()
    )
    return {product.id: product for product in products}


def set_items(order, requested):
    """Make the order contain exactly `requested` and adjust the stock.

    requested maps product_id to quantity. Nothing changes unless every
    product exists and has enough stock. Prices come from the database, and
    an item that was already in the order keeps the price it had.
    """
    current = {item.product_id: item for item in order.items}
    products = lock_products(current.keys() | requested.keys())

    for product_id, quantity in requested.items():
        product = products.get(product_id)
        already_ordered = product_id in current
        if product is None or not (product.is_active or already_ordered):
            abort(404, description=f"Product {product_id} not found")
        available = product.stock + (current[product_id].quantity if already_ordered else 0)
        if quantity > available:
            abort(
                409,
                description=f"Not enough stock for '{product.name}': "
                f"{quantity} requested, {available} available",
            )

    for product_id, item in current.items():
        products[product_id].stock += item.quantity
        if product_id not in requested:
            order.items.remove(item)
    for product_id, quantity in requested.items():
        product = products[product_id]
        product.stock -= quantity
        if product_id in current:
            current[product_id].quantity = quantity
        else:
            order.items.append(
                OrderItem(product=product, quantity=quantity, unit_price=product.price)
            )


def return_items(order):
    """Put the goods of a cancelled or deleted order back in stock."""
    products = lock_products([item.product_id for item in order.items])
    for item in order.items:
        products[item.product_id].stock += item.quantity
