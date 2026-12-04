from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.models.ticket import Ticket, TicketStatus
from app.models.user import User, UserRole


ACTIVE_STATUSES = (
    TicketStatus.OPEN,
    TicketStatus.IN_PROGRESS,
    TicketStatus.PENDING_CUSTOMER,
)


def choose_agent(db: Session, department: str) -> User | None:
    agents = list(db.scalars(
        select(User)
        .where(
            User.role == UserRole.SUPPORT_AGENT,
            User.is_active.is_(True),
            func.lower(User.department) == department.strip().lower(),
        )
        .order_by(User.id)
    ).all())

    if not agents and department.strip().lower() != "general support":
        agents = list(db.scalars(
            select(User)
            .where(
                User.role == UserRole.SUPPORT_AGENT,
                User.is_active.is_(True),
                func.lower(User.department) == "general support",
            )
            .order_by(User.id)
        ).all())

    if not agents:
        return None

    def open_ticket_count(agent: User) -> int:
        return db.scalar(
            select(func.count(Ticket.id)).where(
                Ticket.assigned_agent_id == agent.id,
                Ticket.status.in_(ACTIVE_STATUSES),
            )
        ) or 0

    return min(agents, key=lambda agent: (open_ticket_count(agent), agent.id))


def assign_ticket(db: Session, ticket: Ticket, department: str) -> User | None:
    agent = choose_agent(db, department)
    ticket.assigned_agent_id = agent.id if agent else None
    return agent


def fallback_assign_ticket(db: Session, ticket: Ticket) -> User | None:
    return assign_ticket(db, ticket, "General Support")
