
from sqlalchemy import select
from sqlalchemy.orm import Session, selectinload

from app.models.user import User
from app.models.role import Role
from app.core.logging import get_logger


logger = get_logger(__name__)


def get_user_by_email(
    db: Session,
    email: str
) -> User | None:
    statement = select(User).where(User.email == email)

    return db.scalar(statement)


def get_user_by_username(
    db: Session,
    username: str
) -> User | None:
    statement = select(User).where(User.username == username)

    return db.scalar(statement)


def get_user_by_id(
    db: Session,
    user_id: int
) -> User | None:
    statement = select(User).where(User.id == user_id)

    return db.scalar(statement)


def get_users_with_roles_and_permissions(db: Session) -> list[User]:
    statement = (
        select(User)
        .options(
            selectinload(User.roles).selectinload(Role.permissions)
        )
        .order_by(User.id)
    )
    users = list(db.scalars(statement).all())
    logger.info("Loaded %d users with roles and permissions", len(users))
    return users


def create_user(
    db: Session,
    *,
    email: str,
    username: str,
    full_name: str | None,
    hashed_password: str
) -> User:
    new_user = User(
        email=email,
        username=username,
        full_name=full_name,
        hashed_password=hashed_password
    )

    db.add(new_user)

    # Send INSERT to the database without committing the transaction.
    db.flush()

    # Load database-generated values such as id and timestamps.
    db.refresh(new_user)

    logger.info("Created user record in the current transaction")
    return new_user
