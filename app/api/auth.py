
from datetime import datetime, timezone
from typing import Any

from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.responses import Response
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy.orm import Session

from app.api.dependencies import get_access_token_payload
from app.core.config import settings
from app.core.security import create_access_token
from app.db.session import get_db
from app.repositories.token_repository import revoke_access_token
from app.schemas.user import (
    UserRegister,
    UserResponse,
    TokenResponse,
    LogoutResponse
)

from app.services.auth_services import (
    register_user,
    authenticate_user,
)


router = APIRouter(
    prefix="/auth",
    tags=["Authentication"],
)


@router.post(
    "/register",
    response_model=UserResponse,
    status_code=status.HTTP_201_CREATED,
)
def register(
    user_data: UserRegister,
    db: Session = Depends(get_db),
):
    user = register_user(
        db=db,
        user_data=user_data,
    )

    return user


@router.post(
    "/login",
    response_model=TokenResponse,
)
def login(
    form_data: OAuth2PasswordRequestForm = Depends(),
    db: Session = Depends(get_db),
):
    user = authenticate_user(
        db=db,
        email=form_data.username,
        password=form_data.password,
    )

    access_token = create_access_token(
        user_id=user.id,
        email=user.email,
        display_name=user.full_name,
        roles=[role.name for role in user.roles],
    )

    return TokenResponse(
        access_token=access_token,
        token_type="bearer",
        expires_in=settings.ACCESS_TOKEN_EXPIRE_MINUTES * 60,
    )


@router.post(
    "/logout",
    status_code=status.HTTP_200_OK,
)
def logout(
    payload: dict[str, Any] = Depends(get_access_token_payload),
    db: Session = Depends(get_db),
) -> LogoutResponse:
    jti = payload.get("jti")
    expires_at = payload.get("exp")
    if not isinstance(jti, str) or not isinstance(expires_at, (int, float)):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid authentication token",
            headers={"WWW-Authenticate": "Bearer"},
        )

    revoke_access_token(
        db,
        jti=jti,
        expires_at=datetime.fromtimestamp(expires_at, tz=timezone.utc),
    )
    return LogoutResponse(message="Successfully Logged out")
