from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy import select

from app.api.routes.auth import router as auth_router
from app.api.routes.health import router as health_router
from app.api.routes.tickets import router as tickets_router
from app.api.routes.ai import router as ai_router
from app.api.routes.approvals import router as approvals_router
from app.api.routes.ai_responses import router as ai_responses_router
from app.api.routes.dashboard import router as dashboard_router
from app.api.routes.users import router as users_router
from app.core.config import settings
from app.core.security import hash_password
from app.database.base import Base
from app.database.session import SessionLocal, engine
from app.models.user import User, UserRole


@asynccontextmanager
async def lifespan(_: FastAPI):
    Base.metadata.create_all(bind=engine)
    db = SessionLocal()
    try:
        demo_users = (
            (
                settings.demo_admin_email,
                "Demo Administrator",
                settings.demo_admin_password,
                UserRole.ADMIN,
            ),
            (
                settings.demo_agent_email,
                "Demo Support Agent",
                settings.demo_agent_password,
                UserRole.SUPPORT_AGENT,
            ),
        )
        for email, full_name, password, role in demo_users:
            existing = db.scalar(select(User).where(User.email == email.lower()))
            if existing is None:
                db.add(
                    User(
                        full_name=full_name,
                        email=email.lower(),
                        password_hash=hash_password(password),
                        role=role,
                        is_active=True,
                        department=(
                            settings.demo_agent_department
                            if role == UserRole.SUPPORT_AGENT
                            else None
                        ),
                    )
                )
            elif role == UserRole.SUPPORT_AGENT and existing.department is None:
                existing.department = settings.demo_agent_department
        db.commit()
    finally:
        db.close()
    yield


app = FastAPI(
    title=settings.app_name,
    version="0.1.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(health_router)
app.include_router(auth_router)
app.include_router(tickets_router)
app.include_router(ai_router)
app.include_router(ai_responses_router)
app.include_router(approvals_router)
app.include_router(dashboard_router)
app.include_router(users_router)

