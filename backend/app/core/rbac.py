from fastapi import HTTPException, status

from app.models.user import UserRole


ROLE_PRIORITY: dict[UserRole, int] = {
    UserRole.OWNER: 50,
    UserRole.ADMIN: 40,
    UserRole.ENGINEER: 30,
    UserRole.OPERATOR: 20,
    UserRole.VIEWER: 10,
}


def require_minimum_role(actual_role: UserRole, required_role: UserRole) -> None:
    if ROLE_PRIORITY[actual_role] < ROLE_PRIORITY[required_role]:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Insufficient permissions",
        )
