from revoshop.extensions import db

ORDER_STATUSES = ("pending", "paid", "shipped", "completed", "cancelled")

# Which status may follow which.
NEXT_STATUSES = {
    "pending": ("paid", "cancelled"),
    "paid": ("shipped", "cancelled"),
    "shipped": ("completed",),
    "completed": (),
    "cancelled": (),
}

# An order is active until it is completed or cancelled.
ACTIVE_STATUSES = ("pending", "paid", "shipped")

# Until it is shipped, the goods of an order are still in the warehouse.
RESERVED_STATUSES = ("pending", "paid")

# Association table for the many-to-many relationship between orders and
# products. The composite primary key stops a product appearing twice in one
# order. unit_price is the price at the time of purchase.
order_items = db.Table(
    "order_items",
    db.Column(
        "order_id",
        db.Integer,
        db.ForeignKey("orders.id", ondelete="CASCADE"),
        primary_key=True,
    ),
    db.Column(
        "product_id",
        db.Integer,
        db.ForeignKey("products.id", ondelete="RESTRICT"),
        primary_key=True,
        index=True,
    ),
    db.Column("quantity", db.Integer, nullable=False, server_default="1"),
    db.Column("unit_price", db.Numeric(12, 2), nullable=False),
    db.CheckConstraint("quantity > 0", name="quantity_positive"),
    db.CheckConstraint("unit_price >= 0", name="unit_price_non_negative"),
)


class OrderItem(db.Model):
    """One row of order_items, so quantity and unit_price can be used as attributes."""

    __table__ = order_items

    order = db.relationship("Order", back_populates="items")
    product = db.relationship("Product")

    def to_dict(self):
        return {
            "product": self.product.to_summary(),
            "quantity": self.quantity,
            "unit_price": float(self.unit_price),
            "line_total": float(self.quantity * self.unit_price),
        }


class Order(db.Model):
    __tablename__ = "orders"
    __table_args__ = (
        db.CheckConstraint(
            "status IN ('pending', 'paid', 'shipped', 'completed', 'cancelled')",
            name="status_allowed",
        ),
    )

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(
        db.Integer,
        db.ForeignKey("users.id", ondelete="RESTRICT"),
        nullable=False,
        index=True,
    )
    status = db.Column(db.String(20), nullable=False, server_default="pending")
    created_at = db.Column(
        db.DateTime(timezone=True), nullable=False, server_default=db.func.now()
    )

    user = db.relationship("User", back_populates="orders")

    items = db.relationship(
        "OrderItem",
        back_populates="order",
        cascade="all, delete-orphan",
        order_by=order_items.c.product_id,
    )
    # Read-only shortcut to the products. New rows go through items, because
    # append() could not fill quantity and unit_price.
    products = db.relationship(
        "Product", secondary=order_items, back_populates="orders", viewonly=True
    )

    def to_dict(self):
        return {
            "id": self.id,
            "user_id": self.user_id,
            "status": self.status,
            "total": float(sum(item.quantity * item.unit_price for item in self.items)),
            "created_at": self.created_at.isoformat(),
            "items": [item.to_dict() for item in self.items],
        }
