from sqlalchemy import select
from sqlalchemy.orm import Session

from backend.app.models.user import User
from backend.app.core.security import hash_password, verify_password


def get_user_by_email(db: Session, email: str) -> User | None:
    """Retrieve a user using their normalized email address."""

    normalized_email = email.strip().lower()

    statement = select(User).where(
        User.email == normalized_email
    )

    return db.scalar(statement)


def create_user(
    db: Session,
    full_name: str,
    email: str,
    password: str,
) -> User:
    """Create a new user with a securely hashed password."""

    normalized_email = email.strip().lower()

    existing_user = get_user_by_email(db, normalized_email)

    if existing_user:
        raise ValueError("Email address is already registered.")

    new_user = User(
        full_name=full_name.strip(),
        email=normalized_email,
        hashed_password=hash_password(password),
        is_active=True,
        is_email_verified=False,
    )

    try:
        db.add(new_user)
        db.commit()
        db.refresh(new_user)

        return new_user

    except Exception:
        db.rollback()
        raise


def authenticate_user(
    db: Session,
    email: str,
    password: str,
) -> User | None:
    """Authenticate a user using email and password."""

    user = get_user_by_email(db, email)

    if not user:
        return None

    if not verify_password(password, user.hashed_password):
        return None

    if not user.is_active:
        return None

    return user