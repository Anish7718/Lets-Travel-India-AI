from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError
from sqlalchemy import update

from backend.app.db.session import get_db

from backend.app.schemas.auth import (
    UserRegister,
    UserLogin,
    UserResponse,
    TokenResponse,
    RefreshTokenRequest,
    LogoutResponse,
)

from backend.app.services.user_service import (
    create_user,
    authenticate_user,
)

from backend.app.services.refresh_token_service import (
    issue_refresh_token,
    get_valid_refresh_token,
    revoke_refresh_token,
)

from backend.app.core.security import create_access_token

from backend.app.api.deps import get_current_user
from backend.app.models.user import User
from backend.app.models.security import RefreshToken


router = APIRouter(prefix="/auth", tags=["Authentication"])


# User Registration
@router.post(
    "/register",
    response_model=UserResponse,
    status_code=status.HTTP_201_CREATED,
)
def register_user(
    user_data: UserRegister,
    db: Session = Depends(get_db),
):
    try:
        new_user = create_user(
            db=db,
            full_name=user_data.full_name,
            email=user_data.email,
            password=user_data.password,
        )
        return new_user

    except ValueError as exc:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=str(exc),
        )

    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Email address is already registered.",
        )


# User Login
@router.post(
    "/login",
    response_model=TokenResponse,
    status_code=status.HTTP_200_OK,
)
def login_user(
    user_data: UserLogin,
    db: Session = Depends(get_db),
):
    user = authenticate_user(
        db=db,
        email=user_data.email,
        password=user_data.password,
    )

    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect email or password.",
            headers={"WWW-Authenticate": "Bearer"},
        )

    access_token = create_access_token(
        subject=str(user.id),
        token_version=user.token_version,
    )

    refresh_token = issue_refresh_token(
        db=db,
        user=user,
    )

    return TokenResponse(
        access_token=access_token,
        refresh_token=refresh_token,
        token_type="bearer",
    )


# Get Current User Profile
@router.get(
    "/me",
    response_model=UserResponse,
    status_code=status.HTTP_200_OK,
)
def get_my_profile(
    current_user: User = Depends(get_current_user),
):
    return current_user


# Refresh Access Token
@router.post(
    "/refresh",
    response_model=TokenResponse,
    status_code=status.HTTP_200_OK,
)
def refresh_access_token(
    token_data: RefreshTokenRequest,
    db: Session = Depends(get_db),
):
    token_record = get_valid_refresh_token(
        db=db,
        raw_token=token_data.refresh_token,
    )

    if not token_record:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or expired refresh token.",
        )

    user = db.get(User, token_record.user_id)

    if not user or not user.is_active:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="User account is inactive or unavailable.",
        )

    revoke_refresh_token(
        db=db,
        token_record=token_record,
    )

    new_access_token = create_access_token(
        subject=str(user.id),
        token_version=user.token_version,
    )

    new_refresh_token = issue_refresh_token(
        db=db,
        user=user,
    )

    return TokenResponse(
        access_token=new_access_token,
        refresh_token=new_refresh_token,
        token_type="bearer",
    )


# User Logout
@router.post(
    "/logout",
    response_model=LogoutResponse,
    status_code=status.HTTP_200_OK,
)
def logout_user(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    try:
        # Increment token version to invalidate existing access tokens
        current_user.token_version += 1

        # Revoke all active refresh tokens belonging to this user
        db.execute(
            update(RefreshToken)
            .where(
                RefreshToken.user_id == current_user.id,
                RefreshToken.revoked.is_(False),
            )
            .values(revoked=True)
        )

        # Commit both changes atomically
        db.commit()

    except Exception:
        db.rollback()
        raise

    return LogoutResponse(
        message="Successfully logged out."
    )