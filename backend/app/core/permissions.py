from fastapi import HTTPException, status

from app.models.user import User, UserRole


def require_roles(user: User, *roles: UserRole) -> User:
    if user.role not in roles:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You do not have permission to perform this action",
        )
    return user

