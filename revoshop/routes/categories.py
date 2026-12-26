from flask import Blueprint, abort, jsonify

from revoshop.errors import error_response
from revoshop.extensions import db
from revoshop.helpers import commit_or_error, read_json
from revoshop.models import Category, Product
from revoshop.validators import CATEGORY_FIELDS, validate_category

categories_bp = Blueprint("categories", __name__, url_prefix="/categories")


def find_category(category_id):
    category = db.session.get(Category, category_id)
    if category is None:
        abort(404, description=f"Category {category_id} not found")
    return category


def apply_fields(category, data):
    for field in CATEGORY_FIELDS:
        if field in data:
            value = data[field]
            setattr(category, field, value.strip() if field == "name" else value)


@categories_bp.route("", methods=["GET"])
def list_categories():
    categories = db.session.scalars(db.select(Category).order_by(Category.id))
    return jsonify([category.to_dict() for category in categories]), 200


@categories_bp.route("/<int:category_id>", methods=["GET"])
def get_category(category_id):
    return jsonify(find_category(category_id).to_dict_with_products()), 200


@categories_bp.route("", methods=["POST"])
def create_category():
    data = read_json()
    message, status = validate_category(data)
    if message:
        return error_response(message, status)

    category = Category()
    apply_fields(category, data)
    db.session.add(category)
    failure = commit_or_error(f"Category name '{data['name'].strip()}' already exists")
    if failure:
        return failure
    return jsonify(category.to_dict()), 201


@categories_bp.route("/<int:category_id>", methods=["PUT"])
def update_category(category_id):
    category = find_category(category_id)
    data = read_json()
    message, status = validate_category(data, partial=True)
    if message:
        return error_response(message, status)

    apply_fields(category, data)
    failure = commit_or_error("Category name already exists")
    if failure:
        return failure
    return jsonify(category.to_dict()), 200


@categories_bp.route("/<int:category_id>", methods=["DELETE"])
def delete_category(category_id):
    category = find_category(category_id)
    # Hidden products count too: past orders still show them.
    in_use = db.session.scalar(
        db.select(db.func.count(Product.id)).where(Product.category_id == category_id)
    )
    if in_use:
        return error_response(
            f"Cannot delete category {category_id}: {in_use} product(s) still use it", 409
        )

    db.session.delete(category)
    # The foreign key is the last guard if a product arrives after the count.
    failure = commit_or_error(f"Cannot delete category {category_id}: products still use it")
    if failure:
        return failure
    return jsonify({"message": f"Category {category_id} deleted"}), 200
