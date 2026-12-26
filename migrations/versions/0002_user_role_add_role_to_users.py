"""add role to users

Revision ID: 0002_user_role
Revises: 0001_initial
Create Date: 2026-12-26 09:53:28.253819

"""
from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision = '0002_user_role'
down_revision = '0001_initial'
branch_labels = None
depends_on = None


def upgrade():
    # Existing users receive 'customer' from the server default.
    with op.batch_alter_table('users', schema=None) as batch_op:
        batch_op.add_column(sa.Column('role', sa.String(length=20), server_default='customer', nullable=False))
        # Added by hand: autogenerate does not detect CHECK constraints.
        batch_op.create_check_constraint(batch_op.f('ck_users_role_allowed'), "role IN ('customer', 'admin')")


def downgrade():
    with op.batch_alter_table('users', schema=None) as batch_op:
        batch_op.drop_constraint(batch_op.f('ck_users_role_allowed'), type_='check')
        batch_op.drop_column('role')
