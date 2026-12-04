from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.security import get_current_user
from app.database.session import get_db
from app.models.ai_response import AIResponse
from app.models.user import User
from app.schemas.ai import AIResponseData


router = APIRouter(prefix="/api/v1/tickets", tags=["ai-response"])


@router.get("/{ticket_id}/ai-response", response_model=AIResponseData)
def get_latest_ai_response(
    ticket_id: int,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
) -> AIResponse:
    response = db.scalar(
        select(AIResponse)
        .where(AIResponse.ticket_id == ticket_id)
        .order_by(AIResponse.created_at.desc())
    )
    if response is None:
        raise HTTPException(status_code=404, detail="No AI response exists for this ticket")
    return response
