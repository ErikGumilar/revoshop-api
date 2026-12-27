from flask import Blueprint, abort, jsonify, request

from revoshop.errors import error_response
from revoshop.extensions import db
from revoshop.helpers import commit_or_error, read_json
from revoshop.models import NEXT_STATUSES, RESERVED_STATUSES, Order, OrderItem, Product, User
from revoshop.stock import return_items, set_items
from revoshop.validators import validate_new_order, validate_order_update

orders_bp = Blueprint("orders", __name__, url_prefix="/orders")


def find_order(order_id, lock=False):
    order = db.session.get(Order, order_id, with_for_update=lock or None)
    if order is None:
        abort(404, description=f"Order {order_id} not found")
    return order


def find_user(user_id):
    user = db.session.get(User, user_id)
    if user is None:
        abort(404, description=f"User {user_id} not found")
    return user


def quantities(items):
    return {item["product_id"]: item["quantity"] for item in items}


@orders_bp.route("", methods=["POST"])
def create_order():
    data = read_json()
    message, status = validate_new_order(data)
    if message:
        return error_response(message, status)

    order = Order(user_id=find_user(data["user_id"]).id)
    set_items(order, quantities(data["items"]))
    db.session.add(order)
    # The order, its items, and the stock change are saved together or not at all.
    failure = commit_or_error("The order conflicts with existing data")
    if failure:
        return failure
    return jsonify(order.to_dict()), 201


@orders_bp.route("", methods=["GET"])
def list_orders():
    """List every order, or with ?user_id=<id> only those of the current user."""
    query = (
        db.select(Order)
        # Load items, products and categories up front instead of row by row.
        .options(
            db.selectinload(Order.items)
            .joinedload(OrderItem.product)
            .joinedload(Product.category)
        )
        .order_by(Order.id)
    )
    if "user_id" in request.args:
        user_id = request.args.get("user_id", type=int)
        if user_id is None:
            return error_response("user_id must be an integer, for example /orders?user_id=1", 400)
        query = query.where(Order.user_id == find_user(user_id).id)

    return jsonify([order.to_dict() for order in db.session.scalars(query)]), 200


@orders_bp.route("/<int:order_id>", methods=["GET"])
def get_order(order_id):
    return jsonify(find_order(order_id).to_dict()), 200


@orders_bp.route("/<int:order_id>", methods=["PUT"])
def update_order(order_id):
    order = find_order(order_id, lock=True)
    data = read_json()
    message, status = validate_order_update(data)
    if message:
        return error_response(message, status)

    if "items" in data:
        if order.status != "pending":
            return error_response(
                f"Items can only change while the order is pending; it is {order.status}", 409
            )
        set_items(order, quantities(data["items"]))

    new_status = data.get("status", order.status)
    if new_status != order.status:
        if new_status not in NEXT_STATUSES[order.status]:
            return error_response(
                f"An order cannot go from {order.status} to {new_status}", 409
            )
        if new_status == "cancelled":
            return_items(order)
        order.status = new_status

    failure = commit_or_error("The order conflicts with existing data")
    if failure:
        return failure
    return jsonify(order.to_dict()), 200


@orders_bp.route("/<int:order_id>", methods=["DELETE"])
def delete_order(order_id):
    order = find_order(order_id, lock=True)
    if order.status in RESERVED_STATUSES:
        return_items(order)
    db.session.delete(order)
    failure = commit_or_error(f"Cannot delete order {order_id}: it is still in use")
    if failure:
        return failure
    return jsonify({"message": f"Order {order_id} deleted"}), 200
