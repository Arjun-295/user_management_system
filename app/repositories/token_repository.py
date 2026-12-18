from datetime import datetime

from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.models.revoked_access_token import RevokedAccessToken
from app.core.logging import get_logger


logger = get_logger(__name__)


def is_access_token_revoked(db: Session, jti: str) -> bool:
    return db.get(RevokedAccessToken, jti) is not None


def revoke_access_token(
    db: Session,
    *,
    jti: str,
    expires_at: datetime,
) -> None:
    if is_access_token_revoked(db, jti):
        logger.info("Access token was already revoked")
        return

    db.add(RevokedAccessToken(jti=jti, expires_at=expires_at))
    try:
        db.commit()
        logger.info("Access token revoked")
    except IntegrityError:
        db.rollback()
        if not is_access_token_revoked(db, jti):
            logger.error("Failed to persist access-token revocation")
            raise
        logger.info("Access-token revocation was persisted concurrently")
