
from fastapi import HTTPException, status
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session
from sqlalchemy import select

from app.schemas.user import UserRegister
from app.models.user import User
from app.models.role import Role

from app.repositories import user_repository
from app.core.security import hash_password, verify_password
from app.core.logging import get_logger


logger = get_logger(__name__)


def register_user(
    db: Session,
    user_data: UserRegister,
) -> User:

    email = str(user_data.email).strip().lower()
    username = user_data.username.strip()

    # Check duplicate email
    existing_email = user_repository.get_user_by_email(
        db, email
    )

    if existing_email:
        logger.warning(
            "User registration rejected because the email is already registered"
        )
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Email is already registered",
        )

    # Check duplicate username
    existing_username = user_repository.get_user_by_username(
        db, username
    )

    if existing_username:
        logger.warning(
            "User registration rejected because the username is already taken"
        )
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Username is already taken",
        )

    # Hash password before saving
    hashed_password = hash_password(user_data.password)

    try:
        new_user = user_repository.create_user(
            db=db,
            email=email,
            username=username,
            full_name=user_data.full_name,
            hashed_password=hashed_password,
        )

        default_role = db.scalar(
            select(Role).where(Role.name == "user")
        )
        if default_role is None:
            logger.error(
                "User registration failed because the default role is missing"
            )
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Default user role is not configured",
            )

        new_user.roles.append(default_role)

        db.commit()
        db.refresh(new_user)

        logger.info("User registration completed")
        return new_user

    except IntegrityError:
        db.rollback()
        logger.warning("User registration failed due to a database constraint")

        # Handle concurrent registration attempts.
        if user_repository.get_user_by_email(db, email):
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="Email is already registered",
            )

        if user_repository.get_user_by_username(db, username):
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="Username is already taken",
            )

        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="User could not be created due to a database constraint",
        )

    except Exception:
        db.rollback()
        logger.error("User registration failed; transaction rolled back")
        raise


def authenticate_user(
    db: Session,
    *,
    email: str,
    password: str,
) -> User:

    email = email.strip().lower()

    user = user_repository.get_user_by_email(
        db, email
    )

    # Use the same error for unknown email and wrong password.
    if not user or not verify_password(
        password,
        user.hashed_password,
    ):
        logger.warning("User authentication failed")
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid email or password",
            headers={"WWW-Authenticate": "Bearer"},
        )

    if not user.is_active:
        logger.warning("Authentication rejected for an inactive account")
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Your account is inactive",
        )

    logger.info("User authentication succeeded")
    return user
