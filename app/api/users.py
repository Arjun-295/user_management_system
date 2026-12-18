from fastapi import APIRouter, Depends

from app.api.dependencies import get_current_user, require_permission
from app.db.session import get_db
from app.models.user import User
from app.repositories import user_repository
from app.schemas.user import AdminUserResponse, UserProfileResponse
from sqlalchemy.orm import Session


router = APIRouter(
    prefix="/users",
    tags=["Users"],
)


@router.get("", response_model=list[AdminUserResponse])
def list_users(
    current_user: User = Depends(require_permission("users.read")),
    db: Session = Depends(get_db),
) -> list[AdminUserResponse]:
    users = user_repository.get_users_with_roles_and_permissions(db)
    return [
        AdminUserResponse(
            id=user.id,
            email=user.email,
            username=user.username,
            full_name=user.full_name,
            is_active=user.is_active,
            roles=sorted(role.name for role in user.roles),
            permissions=sorted({
                permission.name
                for role in user.roles
                for permission in role.permissions
            }),
        )
        for user in users
    ]


@router.get("/profile", response_model=UserProfileResponse)
def read_profile(
    current_user: User = Depends(get_current_user),
) -> UserProfileResponse:
    return UserProfileResponse(
        id=current_user.id,
        email=current_user.email,
        display_name=current_user.full_name,
        roles=[role.name for role in current_user.roles],
    )
