from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.permissions import require_roles
from app.core.security import get_current_user
from app.database.session import get_db
from app.models.approval import Approval, ApprovalDecision
from app.models.ai_response import AIResponse, AIResponseStatus
from app.models.message import Message
from app.models.user import User, UserRole
from app.schemas.ai import AIResponseData
from app.schemas.approval import AIResponseUpdate, ApprovalResponse, RejectionRequest
from app.services.ticket_service import log_activity


router = APIRouter(prefix="/api/v1/ai-responses", tags=["ai-approval"])


def get_ai_response(db: Session, response_id: int) -> AIResponse:
    response = db.get(AIResponse, response_id)
    if response is None:
        raise HTTPException(status_code=404, detail="AI response not found")
    return response


@router.patch("/{response_id}", response_model=AIResponseData)
def edit_ai_response(
    response_id: int,
    payload: AIResponseUpdate,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
) -> AIResponse:
    require_roles(user, UserRole.ADMIN, UserRole.SUPPORT_AGENT)
    ai_response = get_ai_response(db, response_id)
    if ai_response.status != AIResponseStatus.PENDING:
        raise HTTPException(status_code=409, detail="Only pending responses can be edited")
    ai_response.edited_response = payload.edited_response.strip()
    db.commit()
    db.refresh(ai_response)
    return ai_response


@router.post("/{response_id}/approve", response_model=AIResponseData)
def approve_ai_response(
    response_id: int,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
) -> AIResponse:
    require_roles(user, UserRole.ADMIN, UserRole.SUPPORT_AGENT)
    ai_response = get_ai_response(db, response_id)
    if ai_response.status != AIResponseStatus.PENDING:
        raise HTTPException(status_code=409, detail="This response has already been reviewed")

    final_response = (ai_response.edited_response or ai_response.generated_response).strip()
    ai_response.edited_response = final_response
    ai_response.status = AIResponseStatus.APPROVED
    db.add(Approval(
        ai_response_id=ai_response.id,
        agent_id=user.id,
        decision=ApprovalDecision.APPROVED,
    ))
    db.add(Message(
        ticket_id=ai_response.ticket_id,
        sender_id=user.id,
        sender_type="Agent",
        message_body=final_response,
    ))
    log_activity(db, ai_response.ticket_id, user.id, "ai_response_approved", "Approved AI response sent to customer")
    db.commit()
    db.refresh(ai_response)
    return ai_response


@router.post("/{response_id}/reject", response_model=AIResponseData)
def reject_ai_response(
    response_id: int,
    payload: RejectionRequest,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
) -> AIResponse:
    require_roles(user, UserRole.ADMIN, UserRole.SUPPORT_AGENT)
    ai_response = get_ai_response(db, response_id)
    if ai_response.status != AIResponseStatus.PENDING:
        raise HTTPException(status_code=409, detail="This response has already been reviewed")

    ai_response.status = AIResponseStatus.REJECTED
    db.add(Approval(
        ai_response_id=ai_response.id,
        agent_id=user.id,
        decision=ApprovalDecision.REJECTED,
        rejection_reason=payload.rejection_reason.strip(),
    ))
    log_activity(db, ai_response.ticket_id, user.id, "ai_response_rejected", "AI response rejected")
    db.commit()
    db.refresh(ai_response)
    return ai_response


@router.get("/{response_id}/history", response_model=list[ApprovalResponse])
def approval_history(
    response_id: int,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
) -> list[Approval]:
    require_roles(user, UserRole.ADMIN, UserRole.SUPPORT_AGENT)
    get_ai_response(db, response_id)
    return list(db.scalars(
        select(Approval).where(Approval.ai_response_id == response_id).order_by(Approval.approved_at.asc())
    ).all())
