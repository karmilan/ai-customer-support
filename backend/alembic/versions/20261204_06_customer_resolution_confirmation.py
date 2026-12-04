"""Store customer resolution confirmations.

Revision ID: 20261204_06
Revises: 20261204_05
"""

from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


revision: str = "20261204_06"
down_revision: Union[str, None] = "20261204_05"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    bind = op.get_bind()
    inspector = sa.inspect(bind)
    if not inspector.has_table("resolution_confirmations"):
        op.create_table(
            "resolution_confirmations",
            sa.Column("id", sa.Integer(), primary_key=True),
            sa.Column("ticket_id", sa.Integer(), sa.ForeignKey("tickets.id"), nullable=False),
            sa.Column("customer_id", sa.Integer(), sa.ForeignKey("users.id"), nullable=False),
            sa.Column("confirmed", sa.Boolean(), nullable=False),
            sa.Column("message", sa.Text()),
            sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        )
    indexes = {
        index["name"]
        for index in sa.inspect(bind).get_indexes("resolution_confirmations")
    }
    if "ix_resolution_confirmations_ticket_id" not in indexes:
        op.create_index(
            "ix_resolution_confirmations_ticket_id",
            "resolution_confirmations",
            ["ticket_id"],
        )


def downgrade() -> None:
    op.drop_index(
        "ix_resolution_confirmations_ticket_id",
        table_name="resolution_confirmations",
    )
    op.drop_table("resolution_confirmations")
