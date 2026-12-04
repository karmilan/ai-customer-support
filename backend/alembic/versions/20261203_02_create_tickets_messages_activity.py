"""Create ticket management tables.

Revision ID: 20261203_02
Revises: 20261203_01
"""

from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


revision: str = "20261203_02"
down_revision: Union[str, None] = "20261203_01"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


ticket_category = sa.Enum("Technical Support", "Billing", "Account Access", "Refund", "Shipping", "Product Information", "General Inquiry", "Other", name="ticketcategory", create_type=False)
ticket_priority = sa.Enum("Low", "Medium", "High", "Critical", name="ticketpriority", create_type=False)
ticket_status = sa.Enum("Open", "In Progress", "Pending Customer", "Resolved", "Closed", name="ticketstatus", create_type=False)


def upgrade() -> None:
    bind = op.get_bind()
    inspector = sa.inspect(bind)

    if not inspector.has_table("tickets"):
        op.create_table(
            "tickets",
            sa.Column("id", sa.Integer(), primary_key=True),
            sa.Column("ticket_number", sa.String(30), nullable=False),
            sa.Column("customer_id", sa.Integer(), sa.ForeignKey("users.id"), nullable=False),
            sa.Column("assigned_agent_id", sa.Integer(), sa.ForeignKey("users.id")),
            sa.Column("subject", sa.String(300), nullable=False),
            sa.Column("description", sa.Text(), nullable=False),
            sa.Column("category", ticket_category, nullable=False),
            sa.Column("priority", ticket_priority, nullable=False),
            sa.Column("status", ticket_status, nullable=False),
            sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
            sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
            sa.Column("resolved_at", sa.DateTime(timezone=True)),
        )

    ticket_indexes = {item["name"] for item in sa.inspect(bind).get_indexes("tickets")}
    if "ix_tickets_ticket_number" not in ticket_indexes:
        op.create_index("ix_tickets_ticket_number", "tickets", ["ticket_number"], unique=True)
    if "ix_tickets_customer_id" not in ticket_indexes:
        op.create_index("ix_tickets_customer_id", "tickets", ["customer_id"])
    if "ix_tickets_assigned_agent_id" not in ticket_indexes:
        op.create_index("ix_tickets_assigned_agent_id", "tickets", ["assigned_agent_id"])

    if not inspector.has_table("messages"):
        op.create_table(
            "messages",
            sa.Column("id", sa.Integer(), primary_key=True),
            sa.Column("ticket_id", sa.Integer(), sa.ForeignKey("tickets.id"), nullable=False),
            sa.Column("sender_id", sa.Integer(), sa.ForeignKey("users.id"), nullable=False),
            sa.Column("sender_type", sa.String(30), nullable=False),
            sa.Column("message_body", sa.Text(), nullable=False),
            sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        )
    message_indexes = {item["name"] for item in sa.inspect(bind).get_indexes("messages")}
    if "ix_messages_ticket_id" not in message_indexes:
        op.create_index("ix_messages_ticket_id", "messages", ["ticket_id"])

    if not inspector.has_table("activity_logs"):
        op.create_table(
            "activity_logs",
            sa.Column("id", sa.Integer(), primary_key=True),
            sa.Column("ticket_id", sa.Integer(), sa.ForeignKey("tickets.id"), nullable=False),
            sa.Column("user_id", sa.Integer(), sa.ForeignKey("users.id"), nullable=False),
            sa.Column("action", sa.String(100), nullable=False),
            sa.Column("details", sa.Text()),
            sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        )
    activity_indexes = {item["name"] for item in sa.inspect(bind).get_indexes("activity_logs")}
    if "ix_activity_logs_ticket_id" not in activity_indexes:
        op.create_index("ix_activity_logs_ticket_id", "activity_logs", ["ticket_id"])


def downgrade() -> None:
    op.drop_table("activity_logs")
    op.drop_table("messages")
    op.drop_table("tickets")
    ticket_status.drop(op.get_bind(), checkfirst=True)
    ticket_priority.drop(op.get_bind(), checkfirst=True)
    ticket_category.drop(op.get_bind(), checkfirst=True)
