from sqlalchemy import true

from revoshop.extensions import db
from revoshop.models.order import order_items


class Product(db.Model):
    __tablename__ = "products"
    __table_args__ = (
        db.CheckConstraint("price >= 0", name="price_non_negative"),
        db.CheckConstraint("stock >= 0", name="stock_non_negative"),
    )

    id = db.Column(db.Integer, primary_key=True)
    category_id = db.Column(
        db.Integer,
        db.ForeignKey("categories.id", ondelete="RESTRICT"),
        nullable=False,
        index=True,
    )
    name = db.Column(db.String(150), nullable=False)
    description = db.Column(db.Text)
    price = db.Column(db.Numeric(12, 2), nullable=False)
    stock = db.Column(db.Integer, nullable=False, server_default="0")
    is_active = db.Column(db.Boolean, nullable=False, server_default=true())
    created_at = db.Column(
        db.DateTime(timezone=True), nullable=False, server_default=db.func.now()
    )

    category = db.relationship("Category", back_populates="products")
    orders = db.relationship(
        "Order", secondary=order_items, back_populates="products", viewonly=True
    )

    def to_dict(self):
        return {
            "id": self.id,
            "name": self.name,
            "description": self.description,
            "price": float(self.price),
            "stock": self.stock,
            "category_id": self.category_id,
            "category": self.category.name,
            "created_at": self.created_at.isoformat(),
        }

    def to_summary(self):
        """Details for an order item. The current price and stock are left out,
        because they say nothing about what the customer paid."""
        return {
            "id": self.id,
            "name": self.name,
            "description": self.description,
            "category": self.category.name,
        }
