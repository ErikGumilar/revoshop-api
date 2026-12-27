"""Extra `flask` commands."""
import click

from revoshop.config import BASE_DIR
from revoshop.extensions import db
from revoshop.models import Category, Order, Product, User
from revoshop.stock import set_items

SEED_FILE = BASE_DIR / "database" / "seed.sql"


def has_data():
    return any(
        db.session.scalar(db.select(model.id).limit(1)) is not None
        for model in (User, Category, Product)
    )


def register_commands(app):
    @app.cli.command("seed")
    @click.option("--reset", is_flag=True, help="Empty the tables first, even if they hold data.")
    def seed(reset):
        """Load database/seed.sql into an empty database."""
        if reset:
            target = f"{db.engine.url.database} on {db.engine.url.host}"
            click.confirm(f"This deletes all data in {target}. Continue?", abort=True)
        elif has_data():
            click.echo("The database already holds data, so nothing was changed.")
            return

        # End our own transaction, or its locks would block TRUNCATE in the file.
        db.session.remove()
        connection = db.engine.raw_connection()
        try:
            connection.cursor().execute(SEED_FILE.read_text(encoding="utf-8"))
        finally:
            connection.close()
        click.echo("Sample data loaded.")

    @app.cli.command("demo-order")
    @click.option("--username", default="hendra_wijaya", show_default=True)
    def demo_order(username):
        """Link one new order to three products through order_items."""
        user = db.session.scalar(db.select(User).filter_by(username=username))
        products = db.session.scalars(
            db.select(Product).where(Product.is_active).order_by(Product.id).limit(3)
        ).all()
        if user is None or len(products) < 3:
            raise click.ClickException("Load the sample data first: flask seed")

        order = Order(user_id=user.id)
        set_items(order, {product.id: count for count, product in enumerate(products, start=1)})
        db.session.add(order)
        db.session.commit()

        click.echo(f"Order {order.id} for {user.username}:")
        for product in order.products:
            click.echo(f"  - {product.name} (also in orders {[o.id for o in product.orders]})")
