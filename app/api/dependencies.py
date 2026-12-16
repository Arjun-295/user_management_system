
from typing import Any

import jwt

from fastapi import Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer
from pydantic import ValidationError
from sqlalchemy.orm import Session

from app.core.security import decode_access_token
from app.db.session import get_db
from app.repositories import token_repository
from app.repositories import user_repository
from app.schemas.user import AccessTokenSubject
from app.models.user import User


oauth2_scheme = OAuth2PasswordBearer(
    tokenUrl="/api/v1/auth/login",
)


def get_access_token_payload(
    token: str = Depends(oauth2_scheme),
) -> dict[str, Any]:
    try:
        return decode_access_token(token)
    except jwt.InvalidTokenError as error:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or expired token",
            headers={"WWW-Authenticate": "Bearer"},
        ) from error


def get_valid_access_token_payload(
    payload: dict[str, Any] = Depends(get_access_token_payload),
    db: Session = Depends(get_db),
) -> dict[str, Any]:
    jti = payload.get("jti")
    if not isinstance(jti, str) or token_repository.is_access_token_revoked(
        db,
        jti,
    ):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or revoked token",
            headers={"WWW-Authenticate": "Bearer"},
        )
    return payload


def get_access_token_subject(
    payload: dict[str, Any] = Depends(get_valid_access_token_payload),
) -> AccessTokenSubject:
    try:
        return AccessTokenSubject.model_validate_json(payload["sub"])
    except (KeyError, ValidationError) as error:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid authentication token",
            headers={"WWW-Authenticate": "Bearer"},
        ) from error


def get_current_user(
    subject: AccessTokenSubject = Depends(get_access_token_subject),
    db: Session = Depends(get_db),
):
    try:
        user_id = int(subject.id)
    except ValueError as error:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid authentication token",
            headers={"WWW-Authenticate": "Bearer"},
        ) from error

    user = user_repository.get_user_by_id(
        db,
        user_id,
    )
    if user is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="User not found",
        )
    if not user.is_active:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Your account is inactive",
        )
    return user


def require_role(role_name: str):
    def dependency(
        current_user: User = Depends(get_current_user),
    ) -> User:
        role_names = {role.name for role in current_user.roles}
        if role_name not in role_names:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail=f"Role '{role_name}' is required",
            )
        return current_user

    return dependency


def require_permission(permission_name: str):
    def dependency(
        current_user: User = Depends(get_current_user),
    ) -> User:
        permission_names = {
            permission.name
            for role in current_user.roles
            for permission in role.permissions
        }
        if permission_name not in permission_names:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail=f"Permission '{permission_name}' is required",
            )
        return current_user

    return dependency
