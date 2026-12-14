
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.user import User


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

    return new_user
