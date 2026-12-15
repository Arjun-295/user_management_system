import json
import os
import unittest
from datetime import datetime, timedelta, timezone
from uuid import uuid4

os.environ["DATABASE_URL"] = "postgresql+psycopg://test:test@localhost/test"
os.environ["SECRET_KEY"] = "test-secret-key-with-at-least-32-bytes-long"

import jwt
from fastapi import HTTPException
from sqlalchemy import create_engine, func, select
from sqlalchemy.orm import Session, sessionmaker
from sqlalchemy.pool import StaticPool

from app.api.deps import (
    get_access_token_payload,
    get_access_token_subject,
    get_current_user,
    get_valid_access_token_payload,
)
from app.api.v1.endpoints.auth import logout
from app.core.config import settings
from app.core.security import create_access_token, decode_access_token
from app.db.base import Base
from app.models.revoked_access_token import RevokedAccessToken
from app.models.user import User


class AuthLogoutTests(unittest.TestCase):
    def setUp(self) -> None:
        self.engine = create_engine(
            "sqlite://",
            connect_args={"check_same_thread": False},
            poolclass=StaticPool,
        )
        Base.metadata.create_all(self.engine)
        self.session_factory = sessionmaker(
            bind=self.engine,
            expire_on_commit=False,
        )
        self.db: Session = self.session_factory()
        self.user = User(
            email="logout-test@example.com",
            username="logout-test",
            hashed_password="not-used-by-these-tests",
        )
        self.db.add(self.user)
        self.db.commit()
        self.db.refresh(self.user)
        self.token = create_access_token(
            user_id=self.user.id,
            email=self.user.email,
            display_name=None,
            roles=[],
        )
        self.payload = decode_access_token(self.token)

    def tearDown(self) -> None:
        self.db.close()
        self.engine.dispose()

    def test_valid_token_authenticates_current_user(self) -> None:
        payload = get_valid_access_token_payload(
            payload=self.payload,
            db=self.db,
        )
        subject = get_access_token_subject(payload=payload)
        current_user = get_current_user(subject=subject, db=self.db)

        self.assertEqual(current_user.id, self.user.id)

    def test_revoked_token_is_rejected(self) -> None:
        logout(payload=self.payload, db=self.db)

        with self.assertRaises(HTTPException) as raised:
            get_valid_access_token_payload(
                payload=self.payload,
                db=self.db,
            )

        self.assertEqual(raised.exception.status_code, 401)

    def test_expired_token_is_rejected(self) -> None:
        now = datetime.now(timezone.utc)
        expired_at = now - timedelta(minutes=1)
        expired_payload = {
            "sub": json.dumps({"id": str(self.user.id)}),
            "iss": settings.JWT_ISSUER,
            "aud": settings.JWT_AUDIENCE,
            "iat": expired_at - timedelta(minutes=1),
            "nbf": expired_at - timedelta(minutes=1),
            "exp": expired_at,
            "jti": str(uuid4()),
            "token_type": "access",
        }
        expired_token = jwt.encode(
            expired_payload,
            settings.SECRET_KEY,
            algorithm=settings.ALGORITHM,
        )

        with self.assertRaises(HTTPException) as raised:
            get_access_token_payload(token=expired_token)

        self.assertEqual(raised.exception.status_code, 401)

    def test_repeated_logout_is_idempotent(self) -> None:
        first_response = logout(payload=self.payload, db=self.db)
        second_response = logout(payload=self.payload, db=self.db)
        revoked_count = self.db.scalar(
            select(func.count()).select_from(RevokedAccessToken)
        )

        self.assertEqual(first_response.status_code, 204)
        self.assertEqual(second_response.status_code, 204)
        self.assertEqual(revoked_count, 1)


if __name__ == "__main__":
    unittest.main()
