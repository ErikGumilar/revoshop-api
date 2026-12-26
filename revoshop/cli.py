"""Extra `flask` commands."""
import click

from revoshop.extensions import db
from revoshop.models import Order, Product, User, order_items


def register_commands(app):
    @app.cli.command("demo-order")
    @click.option("--username", default="hendra_wijaya", show_default=True)
    def demo_order(username):
        """Link one new order to three products through order_items."""
        user = db.session.scalar(db.select(User).filter_by(username=username))
        products = db.session.scalars(
            db.select(Product).where(Product.is_active).order_by(Product.id).limit(3)
        ).all()
        if user is None or len(products) < 3:
            raise click.ClickException("Load database/seed.sql first.")

        order = Order(user=user)
        db.session.add(order)
        db.session.flush()  # the database assigns order.id here
        db.session.execute(
            db.insert(order_items),
            [
                {
                    "order_id": order.id,
                    "product_id": product.id,
                    "quantity": quantity,
                    "unit_price": product.price,
                }
                for quantity, product in enumerate(products, start=1)
            ],
        )
        db.session.commit()

        click.echo(f"Order {order.id} for {user.username}:")
        for product in order.products:
            click.echo(f"  - {product.name} (also in orders {[o.id for o in product.orders]})")
