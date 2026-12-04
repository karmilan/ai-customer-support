"""Create AI analysis and response tables.

Revision ID: 20261203_03
Revises: 20261203_02
"""

from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


revision: str = "20261203_03"
down_revision: Union[str, None] = "20261203_02"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None

ai_response_status = sa.Enum(
    "Pending",
    "Approved",
    "Rejected",
    name="airesponsestatus",
    create_type=False,
)


def upgrade() -> None:
    bind = op.get_bind()
    inspector = sa.inspect(bind)
    ai_response_status.create(bind, checkfirst=True)

    if not inspector.has_table("ai_analyses"):
        op.create_table(
            "ai_analyses",
            sa.Column("id", sa.Integer(), primary_key=True),
            sa.Column("ticket_id", sa.Integer(), sa.ForeignKey("tickets.id"), nullable=False),
            sa.Column("category", sa.String(100), nullable=False),
            sa.Column("subcategory", sa.String(150), nullable=False),
            sa.Column("sentiment", sa.String(100), nullable=False),
            sa.Column("urgency", sa.String(30), nullable=False),
            sa.Column("priority", sa.String(30), nullable=False),
            sa.Column("recommended_department", sa.String(150), nullable=False),
            sa.Column("summary", sa.Text(), nullable=False),
            sa.Column("confidence", sa.Float(), nullable=False),
            sa.Column("model_name", sa.String(100), nullable=False),
            sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        )
    ai_indexes = {item["name"] for item in sa.inspect(bind).get_indexes("ai_analyses")} if inspector.has_table("ai_analyses") else set()
    if "ix_ai_analyses_ticket_id" not in ai_indexes:
        op.create_index("ix_ai_analyses_ticket_id", "ai_analyses", ["ticket_id"], unique=True)

    if not inspector.has_table("ai_responses"):
        op.create_table(
            "ai_responses",
            sa.Column("id", sa.Integer(), primary_key=True),
            sa.Column("ticket_id", sa.Integer(), sa.ForeignKey("tickets.id"), nullable=False),
            sa.Column("ai_analysis_id", sa.Integer(), sa.ForeignKey("ai_analyses.id")),
            sa.Column("generated_response", sa.Text(), nullable=False),
            sa.Column("edited_response", sa.Text()),
            sa.Column("status", ai_response_status, nullable=False),
            sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
            sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
        )
    response_indexes = {item["name"] for item in sa.inspect(bind).get_indexes("ai_responses")} if sa.inspect(bind).has_table("ai_responses") else set()
    if "ix_ai_responses_ticket_id" not in response_indexes:
        op.create_index("ix_ai_responses_ticket_id", "ai_responses", ["ticket_id"])
    if "ix_ai_responses_ai_analysis_id" not in response_indexes:
        op.create_index("ix_ai_responses_ai_analysis_id", "ai_responses", ["ai_analysis_id"])


def downgrade() -> None:
    op.drop_table("ai_responses")
    op.drop_table("ai_analyses")
    ai_response_status.drop(op.get_bind(), checkfirst=True)
