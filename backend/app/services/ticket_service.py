from datetime import datetime, timezone
from secrets import token_hex

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.activity import ActivityLog
from app.models.ticket import Ticket, TicketStatus


def create_ticket_number(db: Session) -> str:
    while True:
        number = f"TKT-{datetime.now(timezone.utc):%Y%m%d}-{token_hex(3).upper()}"
        if db.scalar(select(Ticket.id).where(Ticket.ticket_number == number)) is None:
            return number


def log_activity(db: Session, ticket_id: int, user_id: int, action: str, details: str | None = None) -> None:
    db.add(ActivityLog(ticket_id=ticket_id, user_id=user_id, action=action, details=details))


def set_resolved_timestamp(ticket: Ticket) -> None:
    if ticket.status in (TicketStatus.RESOLVED, TicketStatus.CLOSED):
        if ticket.resolved_at is None:
            ticket.resolved_at = datetime.now(timezone.utc)
    else:
        ticket.resolved_at = None
