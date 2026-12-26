from revoshop.extensions import db

ORDER_STATUSES = ("pending", "paid", "shipped", "completed", "cancelled")

# An order is active until it is completed or cancelled.
ACTIVE_STATUSES = ("pending", "paid", "shipped")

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

    # Read-only: a plain append() could not fill quantity and unit_price, so
    # rows are inserted into order_items directly.
    products = db.relationship(
        "Product", secondary=order_items, back_populates="orders", viewonly=True
    )
