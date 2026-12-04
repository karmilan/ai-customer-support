from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.api.routes.tickets import get_accessible_ticket
from app.core.security import get_current_user
from app.core.permissions import require_roles
from app.database.session import get_db
from app.models.ai_analysis import AIAnalysis
from app.models.ai_response import AIResponse, AIResponseStatus
from app.models.message import Message
from app.models.user import User, UserRole
from app.schemas.ai import AIAnalysisResponse, AIResponseData
from app.services.ai.llm_client import LLMError
from app.services.ai.analysis_service import analyze_and_route
from app.services.ai.ticket_ai import TicketAIService


router = APIRouter(prefix="/api/v1/tickets", tags=["ai"])


async def get_messages(db: Session, ticket_id: int) -> list[Message]:
    return list(db.scalars(
        select(Message).where(Message.ticket_id == ticket_id).order_by(Message.created_at.asc())
    ).all())


@router.post("/{ticket_id}/analyze", response_model=AIAnalysisResponse)
async def analyze_ticket(
    ticket_id: int,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
) -> AIAnalysis:
    require_roles(user, UserRole.ADMIN, UserRole.SUPPORT_AGENT)
    ticket = get_accessible_ticket(db, ticket_id, user)
    try:
        analysis = await analyze_and_route(db, ticket)
    except LLMError as exc:
        raise HTTPException(status_code=502, detail=str(exc))
    db.commit()
    db.refresh(analysis)
    return analysis


@router.post("/{ticket_id}/generate-response", response_model=AIResponseData)
async def generate_response(
    ticket_id: int,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
) -> AIResponse:
    require_roles(user, UserRole.ADMIN, UserRole.SUPPORT_AGENT)
    ticket = get_accessible_ticket(db, ticket_id, user)
    analysis = db.scalar(select(AIAnalysis).where(AIAnalysis.ticket_id == ticket_id))
    if analysis is None:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Analyse the ticket before generating a response")

    messages = await get_messages(db, ticket_id)
    try:
        generated, _ = await TicketAIService().generate_response(ticket, analysis, messages)
    except LLMError as exc:
        raise HTTPException(status_code=502, detail=str(exc))

    ai_response = AIResponse(
        ticket_id=ticket_id,
        ai_analysis_id=analysis.id,
        generated_response=generated,
        status=AIResponseStatus.PENDING,
    )
    db.add(ai_response)
    db.commit()
    db.refresh(ai_response)
    return ai_response


@router.get("/{ticket_id}/analysis", response_model=AIAnalysisResponse)
def get_analysis(
    ticket_id: int,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
) -> AIAnalysis:
    get_accessible_ticket(db, ticket_id, user)
    analysis = db.scalar(select(AIAnalysis).where(AIAnalysis.ticket_id == ticket_id))
    if analysis is None:
        raise HTTPException(status_code=404, detail="No AI analysis exists for this ticket")
    return analysis
