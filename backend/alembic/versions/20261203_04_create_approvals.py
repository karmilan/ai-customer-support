"""Create AI response approval history table.

Revision ID: 20261203_04
Revises: 20261203_03
"""

from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


revision: str = "20261203_04"
down_revision: Union[str, None] = "20261203_03"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None

approval_decision = sa.Enum(
    "Approved",
    "Rejected",
    name="approvaldecision",
    create_type=False,
)


def upgrade() -> None:
    bind = op.get_bind()
    inspector = sa.inspect(bind)
    approval_decision.create(bind, checkfirst=True)
    if not inspector.has_table("approvals"):
        op.create_table(
            "approvals",
            sa.Column("id", sa.Integer(), primary_key=True),
            sa.Column("ai_response_id", sa.Integer(), sa.ForeignKey("ai_responses.id"), nullable=False),
            sa.Column("agent_id", sa.Integer(), sa.ForeignKey("users.id"), nullable=False),
            sa.Column("decision", approval_decision, nullable=False),
            sa.Column("rejection_reason", sa.Text()),
            sa.Column("approved_at", sa.DateTime(timezone=True), nullable=False),
        )
    indexes = {item["name"] for item in sa.inspect(bind).get_indexes("approvals")}
    if "ix_approvals_ai_response_id" not in indexes:
        op.create_index("ix_approvals_ai_response_id", "approvals", ["ai_response_id"])
    if "ix_approvals_agent_id" not in indexes:
        op.create_index("ix_approvals_agent_id", "approvals", ["agent_id"])


def downgrade() -> None:
    op.drop_table("approvals")
    approval_decision.drop(op.get_bind(), checkfirst=True)
