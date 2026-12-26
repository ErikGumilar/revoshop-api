"""Warm-up product routes: hardcoded data, no database yet."""
from flask import Blueprint, jsonify

products_bp = Blueprint("products", __name__, url_prefix="/products")

PRODUCTS = [
    {"id": 1, "name": "Wireless Earbuds Pro", "price": 349000, "stock": 42},
    {"id": 2, "name": "Mechanical Keyboard 75%", "price": 725000, "stock": 15},
    {"id": 3, "name": "USB-C Fast Charger 65W", "price": 289000, "stock": 60},
    {"id": 4, "name": "Batik Shirt Parang", "price": 275000, "stock": 35},
    {"id": 5, "name": "Dotted Notebook A5", "price": 68500, "stock": 120},
]


@products_bp.route("", methods=["GET"])
def list_products():
    return jsonify(PRODUCTS), 200


@products_bp.route("/<int:product_id>", methods=["GET"])
def get_product(product_id):
    product = next((item for item in PRODUCTS if item["id"] == product_id), None)
    if product is None:
        return jsonify({"error": f"Product {product_id} not found"}), 404
    return jsonify(product), 200
