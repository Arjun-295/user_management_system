from fastapi import APIRouter, Depends

from app.api.dependencies import get_current_user
from app.models.user import User
from app.schemas.user import UserProfileResponse


router = APIRouter(
    prefix="/users",
    tags=["Users"],
)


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
