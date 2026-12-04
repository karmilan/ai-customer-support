import logging

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy import func, or_, select
from sqlalchemy.orm import Session

from app.core.permissions import require_roles
from app.core.security import get_current_user
from app.database.session import get_db
from app.models.message import Message
from app.models.resolution_confirmation import ResolutionConfirmation
from app.models.ticket import Ticket, TicketCategory, TicketPriority, TicketStatus
from app.models.user import User, UserRole
from app.services.ai.analysis_service import analyze_and_route
from app.services.ai.llm_client import LLMError
from app.services.assignment_service import fallback_assign_ticket
from app.schemas.ticket import (
    MessageCreate,
    MessageResponse,
    TicketCreate,
    TicketListResponse,
    TicketResponse,
    TicketUpdate,
)
from app.schemas.resolution import ResolutionConfirmationRequest
from app.services.ticket_service import create_ticket_number, log_activity, set_resolved_timestamp


router = APIRouter(prefix="/api/v1/tickets", tags=["tickets"])
logger = logging.getLogger(__name__)


def get_accessible_ticket(db: Session, ticket_id: int, user: User) -> Ticket:
    ticket = db.get(Ticket, ticket_id)
    if ticket is None:
        raise HTTPException(status_code=404, detail="Ticket not found")
    if user.role == UserRole.CUSTOMER and ticket.customer_id != user.id:
        raise HTTPException(status_code=403, detail="You cannot access this ticket")
    return ticket


@router.post("", response_model=TicketResponse, status_code=status.HTTP_201_CREATED)
async def create_ticket(payload: TicketCreate, db: Session = Depends(get_db), user: User = Depends(get_current_user)) -> Ticket:
    ticket = Ticket(
        ticket_number=create_ticket_number(db),
        customer_id=user.id,
        subject=payload.subject.strip(),
        description=payload.description.strip(),
    )
    db.add(ticket)
    db.flush()
    db.add(Message(ticket_id=ticket.id, sender_id=user.id, sender_type="Customer", message_body=payload.description.strip()))
    log_activity(db, ticket.id, user.id, "ticket_created", "Ticket created")
    db.commit()
    db.refresh(ticket)
    try:
        await analyze_and_route(db, ticket)
    except LLMError as exc:
        fallback_assign_ticket(db, ticket)
        logger.warning("Ticket %s could not be AI-routed: %s", ticket.ticket_number, exc)
    db.commit()
    db.refresh(ticket)
    return ticket


@router.post("/route-unassigned")
async def route_unassigned_tickets(
    limit: int = Query(50, ge=1, le=100),
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
) -> dict:
    require_roles(user, UserRole.ADMIN)
    tickets = list(db.scalars(
        select(Ticket)
        .where(Ticket.assigned_agent_id.is_(None))
        .order_by(Ticket.created_at.asc())
        .limit(limit)
    ).all())

    assigned = 0
    fallback_assigned = 0
    failures: list[dict[str, str]] = []
    for ticket in tickets:
        try:
            await analyze_and_route(db, ticket)
        except LLMError as exc:
            logger.warning("Ticket %s could not be AI-routed: %s", ticket.ticket_number, exc)
            agent = fallback_assign_ticket(db, ticket)
            if agent:
                fallback_assigned += 1
            else:
                failures.append({"ticket_number": ticket.ticket_number, "reason": str(exc)})
                continue
        if ticket.assigned_agent_id is not None:
            assigned += 1
        else:
            failures.append({
                "ticket_number": ticket.ticket_number,
                "reason": "No agent is configured for the recommended department or General Support",
            })

    db.commit()
    return {
        "processed": len(tickets),
        "assigned": assigned,
        "fallback_assigned": fallback_assigned,
        "unassigned": len(tickets) - assigned,
        "failures": failures,
    }


@router.get("", response_model=TicketListResponse)
def list_tickets(
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    search: str | None = None,
    status_filter: TicketStatus | None = Query(None, alias="status"),
    priority: TicketPriority | None = None,
    category: TicketCategory | None = None,
    assigned_to_me: bool = False,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
) -> TicketListResponse:
    statement = select(Ticket)
    if user.role == UserRole.CUSTOMER:
        statement = statement.where(Ticket.customer_id == user.id)
    elif assigned_to_me:
        statement = statement.where(Ticket.assigned_agent_id == user.id)

    if search:
        pattern = f"%{search.strip()}%"
        statement = statement.where(or_(Ticket.subject.ilike(pattern), Ticket.ticket_number.ilike(pattern)))
    if status_filter:
        statement = statement.where(Ticket.status == status_filter)
    if priority:
        statement = statement.where(Ticket.priority == priority)
    if category:
        statement = statement.where(Ticket.category == category)

    count_statement = select(func.count()).select_from(statement.subquery())
    total = db.scalar(count_statement) or 0
    tickets = db.scalars(
        statement.order_by(Ticket.updated_at.desc()).offset((page - 1) * page_size).limit(page_size)
    ).all()
    return TicketListResponse(items=tickets, total=total, page=page, page_size=page_size)


@router.get("/{ticket_id}", response_model=TicketResponse)
def get_ticket(ticket_id: int, db: Session = Depends(get_db), user: User = Depends(get_current_user)) -> Ticket:
    return get_accessible_ticket(db, ticket_id, user)


@router.patch("/{ticket_id}", response_model=TicketResponse)
def update_ticket(
    ticket_id: int,
    payload: TicketUpdate,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
) -> Ticket:
    require_roles(user, UserRole.ADMIN, UserRole.SUPPORT_AGENT)
    ticket = get_accessible_ticket(db, ticket_id, user)

    for field, value in payload.model_dump(exclude_unset=True).items():
        if field == "status" and value in (TicketStatus.RESOLVED, TicketStatus.CLOSED):
            raise HTTPException(
                status_code=409,
                detail="Agents must request customer confirmation before closing a ticket",
            )
        setattr(ticket, field, value)
    set_resolved_timestamp(ticket)
    log_activity(db, ticket.id, user.id, "ticket_updated", "Ticket fields updated")
    db.commit()
    db.refresh(ticket)
    return ticket


@router.post("/{ticket_id}/resolution-confirmation", response_model=TicketResponse)
def confirm_ticket_resolution(
    ticket_id: int,
    payload: ResolutionConfirmationRequest,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
) -> Ticket:
    if user.role != UserRole.CUSTOMER:
        raise HTTPException(status_code=403, detail="Only the ticket customer can confirm resolution")
    ticket = get_accessible_ticket(db, ticket_id, user)
    if ticket.status != TicketStatus.PENDING_CUSTOMER:
        raise HTTPException(status_code=409, detail="This ticket is not awaiting customer confirmation")

    confirmation = ResolutionConfirmation(
        ticket_id=ticket.id,
        customer_id=user.id,
        confirmed=payload.confirmed,
        message=payload.message.strip() if payload.message else None,
    )
    db.add(confirmation)

    if payload.confirmed:
        ticket.status = TicketStatus.CLOSED
        log_activity(db, ticket.id, user.id, "customer_confirmed_resolution", "Customer confirmed the issue is resolved")
        if payload.message and payload.message.strip():
            db.add(Message(
                ticket_id=ticket.id,
                sender_id=user.id,
                sender_type="Customer",
                message_body=payload.message.strip(),
            ))
    else:
        ticket.status = TicketStatus.IN_PROGRESS
        ticket.resolved_at = None
        db.add(Message(
            ticket_id=ticket.id,
            sender_id=user.id,
            sender_type="Customer",
            message_body=payload.message.strip(),
        ))
        log_activity(db, ticket.id, user.id, "customer_reopened_ticket", payload.message.strip())

    set_resolved_timestamp(ticket)
    db.commit()
    db.refresh(ticket)
    return ticket


@router.post("/{ticket_id}/messages", response_model=MessageResponse, status_code=status.HTTP_201_CREATED)
def add_message(ticket_id: int, payload: MessageCreate, db: Session = Depends(get_db), user: User = Depends(get_current_user)) -> Message:
    ticket = get_accessible_ticket(db, ticket_id, user)
    sender_type = "Customer" if user.role == UserRole.CUSTOMER else "Agent"
    message = Message(ticket_id=ticket.id, sender_id=user.id, sender_type=sender_type, message_body=payload.message_body.strip())
    db.add(message)
    log_activity(db, ticket.id, user.id, "message_added", "New message added")
    db.commit()
    db.refresh(message)
    return message


@router.get("/{ticket_id}/messages", response_model=list[MessageResponse])
def list_messages(ticket_id: int, db: Session = Depends(get_db), user: User = Depends(get_current_user)) -> list[Message]:
    ticket = get_accessible_ticket(db, ticket_id, user)
    return list(db.scalars(select(Message).where(Message.ticket_id == ticket.id).order_by(Message.created_at.asc())).all())
