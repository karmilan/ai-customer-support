from datetime import datetime

from pydantic import BaseModel, Field


class AIResponseUpdate(BaseModel):
    edited_response: str = Field(min_length=10)


class RejectionRequest(BaseModel):
    rejection_reason: str = Field(min_length=3, max_length=2000)


class ApprovalResponse(BaseModel):
    id: int
    ai_response_id: int
    agent_id: int
    decision: str
    rejection_reason: str | None
    approved_at: datetime

    model_config = {"from_attributes": True}
