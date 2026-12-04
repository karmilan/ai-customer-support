from fastapi import APIRouter


router = APIRouter(tags=["health"])


@router.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok", "service": "ai-customer-support-api"}


@router.get("/api/v1/health")
def api_health() -> dict[str, str]:
    return {"status": "ok", "service": "ai-customer-support-api"}

