from datetime import datetime
from typing import Literal

from pydantic import BaseModel, Field


class TicketAnalysisResult(BaseModel):
    category: Literal[
        "Technical Support",
        "Billing",
        "Account Access",
        "Refund",
        "Shipping",
        "Product Information",
        "General Inquiry",
        "Other",
    ]
    subcategory: str = Field(min_length=2, max_length=150)
    sentiment: str = Field(min_length=2, max_length=100)
    urgency: Literal["Low", "Medium", "High", "Critical"]
    priority: Literal["Low", "Medium", "High", "Critical"]
    recommended_department: str = Field(min_length=2, max_length=150)
    summary: str = Field(min_length=5, max_length=2000)
    confidence: float = Field(default=0.0, ge=0.0, le=1.0)


class AIAnalysisResponse(BaseModel):
    id: int
    ticket_id: int
    category: str
    subcategory: str
    sentiment: str
    urgency: str
    priority: str
    recommended_department: str
    summary: str
    confidence: float
    model_name: str
    created_at: datetime

    model_config = {"from_attributes": True}


class AIResponseData(BaseModel):
    id: int
    ticket_id: int
    ai_analysis_id: int | None
    generated_response: str
    edited_response: str | None
    status: str
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}
