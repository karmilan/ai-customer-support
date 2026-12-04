"""Add a department to support agents.

Revision ID: 20261204_05
Revises: 20261203_04
"""

from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


revision: str = "20261204_05"
down_revision: Union[str, None] = "20261203_04"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    bind = op.get_bind()
    columns = {column["name"] for column in sa.inspect(bind).get_columns("users")}
    if "department" not in columns:
        op.add_column("users", sa.Column("department", sa.String(length=150), nullable=True))
    indexes = {index["name"] for index in sa.inspect(bind).get_indexes("users")}
    if "ix_users_department" not in indexes:
        op.create_index("ix_users_department", "users", ["department"])


def downgrade() -> None:
    op.drop_index("ix_users_department", table_name="users")
    op.drop_column("users", "department")
