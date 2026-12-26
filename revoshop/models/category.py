from revoshop.extensions import db


class Category(db.Model):
    __tablename__ = "categories"

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False, unique=True)
    description = db.Column(db.Text)
    created_at = db.Column(
        db.DateTime(timezone=True), nullable=False, server_default=db.func.now()
    )

    # passive_deletes="all" leaves the products alone, so the database itself
    # rejects deleting a category that is still in use.
    products = db.relationship("Product", back_populates="category", passive_deletes="all")

    def to_dict(self):
        return {
            "id": self.id,
            "name": self.name,
            "description": self.description,
            "created_at": self.created_at.isoformat(),
        }

    def to_dict_with_products(self):
        products = [product.to_dict() for product in self.products if product.is_active]
        return {**self.to_dict(), "products": products}
