from flask import Blueprint, abort, jsonify

from revoshop.errors import error_response
from revoshop.extensions import db
from revoshop.helpers import commit_or_error, read_json
from revoshop.models import ACTIVE_STATUSES, Category, Order, Product, order_items
from revoshop.validators import PRODUCT_FIELDS, validate_product

products_bp = Blueprint("products", __name__, url_prefix="/products")


def find_product(product_id, lock=False):
    """Return a product that is for sale, or stop with 404."""
    product = db.session.get(Product, product_id, with_for_update=lock or None)
    if product is None or not product.is_active:
        abort(404, description=f"Product {product_id} not found")
    return product


def apply_fields(product, data):
    """Copy only known fields, so a request cannot set id or is_active."""
    for field in PRODUCT_FIELDS:
        if field in data:
            value = data[field]
            setattr(product, field, value.strip() if field == "name" else value)


def category_problem(data):
    if "category_id" in data and db.session.get(Category, data["category_id"]) is None:
        return error_response(f"Category {data['category_id']} not found", 404)
    return None


@products_bp.route("", methods=["GET"])
def list_products():
    products = db.session.scalars(
        db.select(Product)
        .where(Product.is_active)
        .options(db.joinedload(Product.category))
        .order_by(Product.id)
    )
    return jsonify([product.to_dict() for product in products]), 200


@products_bp.route("/<int:product_id>", methods=["GET"])
def get_product(product_id):
    return jsonify(find_product(product_id).to_dict()), 200


@products_bp.route("", methods=["POST"])
def create_product():
    data = read_json()
    message, status = validate_product(data)
    if message:
        return error_response(message, status)
    problem = category_problem(data)
    if problem:
        return problem

    product = Product()
    apply_fields(product, data)
    db.session.add(product)
    failure = commit_or_error("The product conflicts with existing data")
    if failure:
        return failure
    return jsonify(product.to_dict()), 201


@products_bp.route("/<int:product_id>", methods=["PUT"])
def update_product(product_id):
    product = find_product(product_id, lock=True)
    data = read_json()
    message, status = validate_product(data, partial=True)
    if message:
        return error_response(message, status)
    problem = category_problem(data)
    if problem:
        return problem

    apply_fields(product, data)
    failure = commit_or_error("The product conflicts with existing data")
    if failure:
        return failure
    return jsonify(product.to_dict()), 200


@products_bp.route("/<int:product_id>", methods=["DELETE"])
def delete_product(product_id):
    # The lock keeps a new order from claiming the product during the check.
    product = find_product(product_id, lock=True)
    statuses = db.session.scalars(
        db.select(Order.status)
        .join(order_items, order_items.c.order_id == Order.id)
        .where(order_items.c.product_id == product_id)
    ).all()

    active_orders = sum(status in ACTIVE_STATUSES for status in statuses)
    if active_orders:
        return error_response(
            f"Cannot delete product {product_id}: it is in {active_orders} active order(s)", 409
        )

    if statuses:
        # Finished orders still show this product, so hide it instead.
        product.is_active = False
        message = f"Product {product_id} deleted (kept in the history of past orders)"
    else:
        db.session.delete(product)
        message = f"Product {product_id} deleted"

    failure = commit_or_error(f"Cannot delete product {product_id}: it is still in use")
    if failure:
        return failure
    return jsonify({"message": message}), 200
