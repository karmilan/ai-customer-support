from datetime import datetime, timedelta, timezone

from fastapi import APIRouter, Depends
from sqlalchemy import case, func, select
from sqlalchemy.orm import Session

from app.core.security import get_current_user
from app.core.permissions import require_roles
from app.database.session import get_db
from app.models.ticket import Ticket, TicketPriority, TicketStatus
from app.models.user import User, UserRole


router = APIRouter(prefix="/api/v1/dashboard", tags=["dashboard"])


@router.get("/overview")
def overview(db: Session = Depends(get_db), user: User = Depends(get_current_user)) -> dict:
    require_roles(user, UserRole.ADMIN, UserRole.SUPPORT_AGENT)
    total = db.scalar(select(func.count(Ticket.id))) or 0
    open_tickets = db.scalar(
        select(func.count(Ticket.id)).where(Ticket.status.in_([
            TicketStatus.OPEN,
            TicketStatus.IN_PROGRESS,
            TicketStatus.PENDING_CUSTOMER,
        ]))
    ) or 0
    resolved = db.scalar(
        select(func.count(Ticket.id)).where(Ticket.status.in_([
            TicketStatus.RESOLVED,
            TicketStatus.CLOSED,
        ]))
    ) or 0
    high_priority = db.scalar(
        select(func.count(Ticket.id)).where(Ticket.priority.in_([
            TicketPriority.HIGH,
            TicketPriority.CRITICAL,
        ]))
    ) or 0
    recent = db.scalars(select(Ticket).order_by(Ticket.created_at.desc()).limit(5)).all()

    return {
        "total_tickets": total,
        "open_tickets": open_tickets,
        "resolved_tickets": resolved,
        "high_priority_tickets": high_priority,
        "recent_tickets": [
            {
                "id": ticket.id,
                "ticket_number": ticket.ticket_number,
                "subject": ticket.subject,
                "status": ticket.status.value,
                "priority": ticket.priority.value,
                "category": ticket.category.value,
                "created_at": ticket.created_at,
            }
            for ticket in recent
        ],
    }


@router.get("/statistics")
def statistics(db: Session = Depends(get_db), user: User = Depends(get_current_user)) -> dict:
    require_roles(user, UserRole.ADMIN, UserRole.SUPPORT_AGENT)
    category_rows = db.execute(
        select(Ticket.category, func.count(Ticket.id)).group_by(Ticket.category)
    ).all()
    priority_rows = db.execute(
        select(Ticket.priority, func.count(Ticket.id)).group_by(Ticket.priority)
    ).all()

    now = datetime.now(timezone.utc)
    start = now - timedelta(days=29)
    volume_rows = db.execute(
        select(
            func.date(Ticket.created_at).label("day"),
            func.count(Ticket.id).label("count"),
        )
        .where(Ticket.created_at >= start)
        .group_by(func.date(Ticket.created_at))
        .order_by(func.date(Ticket.created_at))
    ).all()

    volume = []
    for offset in range(30):
        day = (start + timedelta(days=offset)).date()
        count = next((row.count for row in volume_rows if str(row.day) == day.isoformat()), 0)
        volume.append({"date": day.isoformat(), "count": count})

    return {
        "tickets_by_category": [
            {"name": category.value, "count": count}
            for category, count in category_rows
        ],
        "tickets_by_priority": [
            {"name": priority.value, "count": count}
            for priority, count in priority_rows
        ],
        "ticket_volume": volume,
    }
