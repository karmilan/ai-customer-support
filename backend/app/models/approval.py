import enum
from datetime import datetime, timezone

from sqlalchemy import DateTime, Enum, ForeignKey, Text
from sqlalchemy.orm import Mapped, mapped_column

from app.database.base import Base


class ApprovalDecision(str, enum.Enum):
    APPROVED = "Approved"
    REJECTED = "Rejected"


class Approval(Base):
    __tablename__ = "approvals"

    id: Mapped[int] = mapped_column(primary_key=True)
    ai_response_id: Mapped[int] = mapped_column(ForeignKey("ai_responses.id"), index=True, nullable=False)
    agent_id: Mapped[int] = mapped_column(ForeignKey("users.id"), index=True, nullable=False)
    decision: Mapped[ApprovalDecision] = mapped_column(
        Enum(ApprovalDecision, values_callable=lambda enum_class: [item.value for item in enum_class]),
        nullable=False,
    )
    rejection_reason: Mapped[str | None] = mapped_column(Text)
    approved_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False, default=lambda: datetime.now(timezone.utc))
