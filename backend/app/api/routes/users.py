from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.permissions import require_roles
from app.core.security import get_current_user
from app.database.session import get_db
from app.models.user import User, UserRole
from app.core.security import hash_password
from app.schemas.auth import UserResponse
from app.schemas.user import AgentCreate, DepartmentUpdate


router = APIRouter(prefix="/api/v1/users", tags=["users"])


@router.get("/agents", response_model=list[UserResponse])
def list_agents(
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
) -> list[User]:
    require_roles(user, UserRole.ADMIN)
    return list(db.scalars(
        select(User).where(User.role == UserRole.SUPPORT_AGENT).order_by(User.full_name)
    ).all())


@router.post("/agents", response_model=UserResponse, status_code=status.HTTP_201_CREATED)
def create_agent(
    payload: AgentCreate,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
) -> User:
    require_roles(user, UserRole.ADMIN)
    email = str(payload.email).lower()
    existing = db.scalar(select(User).where(User.email == email))
    if existing is not None:
        raise HTTPException(status_code=409, detail="A user with this email already exists")
    agent = User(
        full_name=payload.full_name.strip(),
        email=email,
        password_hash=hash_password(payload.password),
        role=UserRole.SUPPORT_AGENT,
        department=payload.department.strip(),
        is_active=True,
    )
    db.add(agent)
    db.commit()
    db.refresh(agent)
    return agent


@router.patch("/{user_id}/department", response_model=UserResponse)
def update_agent_department(
    user_id: int,
    payload: DepartmentUpdate,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
) -> User:
    require_roles(user, UserRole.ADMIN)
    agent = db.get(User, user_id)
    if agent is None or agent.role != UserRole.SUPPORT_AGENT:
        raise HTTPException(status_code=404, detail="Support agent not found")
    agent.department = payload.department.strip()
    db.commit()
    db.refresh(agent)
    return agent
