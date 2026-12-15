from fastapi import APIRouter, Depends

from app.api.deps import get_access_token_subject, get_current_user
from app.models.user import User
from app.schemas.user import AccessTokenSubject, UserProfileResponse


router = APIRouter(
    prefix="/users",
    tags=["Users"],
)


@router.get("/profile", response_model=UserProfileResponse)
def read_profile(
    current_user: User = Depends(get_current_user),
    subject: AccessTokenSubject = Depends(get_access_token_subject),
) -> UserProfileResponse:
    return UserProfileResponse(
        id=current_user.id,
        email=subject.email,
        display_name=subject.display_name,
        roles=subject.roles,
    )
