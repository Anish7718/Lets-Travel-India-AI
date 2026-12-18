from datetime import datetime, timezone

from sqlalchemy import select
from sqlalchemy.orm import Session

from backend.app.models.security import RefreshToken
from backend.app.models.user import User

from backend.app.core.security import (
    create_refresh_token,
    hash_refresh_token,
    get_refresh_token_expiry,
)


def issue_refresh_token(db: Session, user: User) -> str:
    """Generate and store a hashed refresh token."""

    raw_token = create_refresh_token()

    token_record = RefreshToken(
        user_id=user.id,
        token_hash=hash_refresh_token(raw_token),
        expires_at=get_refresh_token_expiry(),
        revoked=False,
    )

    try:
        db.add(token_record)
        db.commit()
    except Exception:
        db.rollback()
        raise

    return raw_token


def get_valid_refresh_token(
    db: Session,
    raw_token: str,
) -> RefreshToken | None:
    """Retrieve a valid, non-expired and non-revoked refresh token."""

    token_hash = hash_refresh_token(raw_token)

    statement = select(RefreshToken).where(
        RefreshToken.token_hash == token_hash,
        RefreshToken.revoked.is_(False),
    )

    token_record = db.scalar(statement)

    if not token_record:
        return None

    expires_at = token_record.expires_at

    if expires_at.tzinfo is None:
        expires_at = expires_at.replace(tzinfo=timezone.utc)

    if expires_at <= datetime.now(timezone.utc):
        return None

    return token_record


def rotate_refresh_token(
    db: Session,
    raw_token: str,
) -> tuple[User, str] | None:
    """
    Atomically revoke the old refresh token and issue a new one.

    SELECT FOR UPDATE prevents concurrent refresh requests from
    successfully rotating the same token.
    """

    token_hash = hash_refresh_token(raw_token)

    statement = (
        select(RefreshToken)
        .where(
            RefreshToken.token_hash == token_hash,
            RefreshToken.revoked.is_(False),
        )
        .with_for_update()
    )

    try:
        token_record = db.scalar(statement)

        if not token_record:
            return None

        expires_at = token_record.expires_at

        if expires_at.tzinfo is None:
            expires_at = expires_at.replace(tzinfo=timezone.utc)

        if expires_at <= datetime.now(timezone.utc):
            return None

        user = db.get(User, token_record.user_id)

        if not user or not user.is_active:
            return None

        new_raw_token = create_refresh_token()

        new_token_record = RefreshToken(
            user_id=user.id,
            token_hash=hash_refresh_token(new_raw_token),
            expires_at=get_refresh_token_expiry(),
            revoked=False,
        )

        token_record.revoked = True
        db.add(new_token_record)

        db.commit()

        return user, new_raw_token

    except Exception:
        db.rollback()
        raise


def revoke_refresh_token(
    db: Session,
    token_record: RefreshToken,
) -> None:
    """Revoke a refresh token."""

    token_record.revoked = True

    try:
        db.commit()
    except Exception:
        db.rollback()
        raise


def revoke_all_user_refresh_tokens(
    db: Session,
    user_id: int,
) -> None:
    """Revoke all active refresh tokens belonging to a user."""

    statement = select(RefreshToken).where(
        RefreshToken.user_id == user_id,
        RefreshToken.revoked.is_(False),
    )

    tokens = db.scalars(statement).all()

    try:
        for token in tokens:
            token.revoked = True

        db.commit()
    except Exception:
        db.rollback()
        raise
