"""Database models. Importing this package registers every table."""
from revoshop.models.category import Category
from revoshop.models.order import (
    ACTIVE_STATUSES,
    NEXT_STATUSES,
    ORDER_STATUSES,
    RESERVED_STATUSES,
    Order,
    OrderItem,
    order_items,
)
from revoshop.models.product import Product
from revoshop.models.user import User

__all__ = [
    "ACTIVE_STATUSES",
    "NEXT_STATUSES",
    "ORDER_STATUSES",
    "RESERVED_STATUSES",
    "Category",
    "Order",
    "OrderItem",
    "Product",
    "User",
    "order_items",
]
