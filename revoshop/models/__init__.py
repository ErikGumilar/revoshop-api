"""Database models. Importing this package registers every table."""
from revoshop.models.category import Category
from revoshop.models.order import Order
from revoshop.models.product import Product
from revoshop.models.user import User

__all__ = ["Category", "Order", "Product", "User"]
