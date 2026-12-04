from datetime import datetime

from pydantic import BaseModel, Field

from app.models.ticket import TicketCategory, TicketPriority, TicketStatus


class TicketCreate(BaseModel):
    subject: str = Field(min_length=3, max_length=300)
    description: str = Field(min_length=10)


class TicketUpdate(BaseModel):
    assigned_agent_id: int | None = None
    status: TicketStatus | None = None
    priority: TicketPriority | None = None
    category: TicketCategory | None = None


class TicketResponse(BaseModel):
    id: int
    ticket_number: str
    customer_id: int
    assigned_agent_id: int | None
    subject: str
    description: str
    category: TicketCategory
    priority: TicketPriority
    status: TicketStatus
    created_at: datetime
    updated_at: datetime
    resolved_at: datetime | None

    model_config = {"from_attributes": True}


class TicketListResponse(BaseModel):
    items: list[TicketResponse]
    total: int
    page: int
    page_size: int


class MessageCreate(BaseModel):
    message_body: str = Field(min_length=1)


class MessageResponse(BaseModel):
    id: int
    ticket_id: int
    sender_id: int
    sender_type: str
    message_body: str
    created_at: datetime

    model_config = {"from_attributes": True}
