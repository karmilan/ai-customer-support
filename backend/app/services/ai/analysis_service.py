from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.ai_analysis import AIAnalysis
from app.models.message import Message
from app.models.ticket import Ticket, TicketCategory, TicketPriority
from app.services.ai.ticket_ai import TicketAIService
from app.services.assignment_service import assign_ticket


async def analyze_and_route(db: Session, ticket: Ticket) -> AIAnalysis:
    messages = list(db.scalars(
        select(Message)
        .where(Message.ticket_id == ticket.id)
        .order_by(Message.created_at.asc())
    ).all())
    result, model_name = await TicketAIService().analyze(ticket, messages)

    analysis = db.scalar(select(AIAnalysis).where(AIAnalysis.ticket_id == ticket.id))
    if analysis is None:
        analysis = AIAnalysis(ticket_id=ticket.id)
        db.add(analysis)

    analysis.category = result.category
    analysis.subcategory = result.subcategory
    analysis.sentiment = result.sentiment
    analysis.urgency = result.urgency
    analysis.priority = result.priority
    analysis.recommended_department = result.recommended_department
    analysis.summary = result.summary
    analysis.confidence = result.confidence
    analysis.model_name = model_name

    ticket.category = TicketCategory(result.category)
    ticket.priority = TicketPriority(result.priority)
    assign_ticket(db, ticket, result.recommended_department)
    return analysis
