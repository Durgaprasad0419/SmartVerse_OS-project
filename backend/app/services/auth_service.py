from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.security import create_access_token, create_refresh_token, hash_password, verify_password
from app.models.organization import Organization
from app.models.user import User, UserRole
from app.schemas.auth import RegisterRequest


class AuthError(Exception):
    pass


class DuplicateRegistrationError(AuthError):
    pass


def register_owner(db: Session, payload: RegisterRequest) -> tuple[User, str, str]:
    existing_org = db.scalar(select(Organization).where(Organization.slug == payload.organization_slug))
    existing_user = db.scalar(select(User).where(User.email == payload.email))
    if existing_org is not None or existing_user is not None:
        raise DuplicateRegistrationError("Organization slug or email already exists")

    organization = Organization(name=payload.organization_name, slug=payload.organization_slug)
    user = User(
        organization=organization,
        email=payload.email,
        full_name=payload.full_name,
        password_hash=hash_password(payload.password),
        role=UserRole.OWNER,
        is_email_verified=False,
    )
    db.add(user)
    db.commit()
    db.refresh(user)

    access_token = create_access_token(
        subject=str(user.id),
        claims={"organization_id": str(user.organization_id), "role": user.role.value},
    )
    refresh_token = create_refresh_token(subject=str(user.id))
    return user, access_token, refresh_token


def authenticate_user(db: Session, email: str, password: str) -> tuple[User, str, str] | None:
    user = db.scalar(select(User).where(User.email == email))
    if user is None or not verify_password(password, user.password_hash):
        return None

    access_token = create_access_token(
        subject=str(user.id),
        claims={"organization_id": str(user.organization_id), "role": user.role.value},
    )
    refresh_token = create_refresh_token(subject=str(user.id))
    return user, access_token, refresh_token
