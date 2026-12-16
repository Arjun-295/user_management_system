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

from app.api.dependencies import (
    get_access_token_payload,
    get_access_token_subject,
    get_current_user,
    get_valid_access_token_payload,
    require_permission,
    require_role,
)
from app.api.auth import logout
from app.api.users import read_profile
from app.core.config import settings
from app.core.security import create_access_token, decode_access_token
from app.db.base import Base
from app.models.revoked_access_token import RevokedAccessToken
from app.models.role import Role
from app.models.user import User
from app.schemas.user import UserRegister
from app.services.auth_services import register_user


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
        self.admin_role = Role(
            name="admin",
            description="Full system administration access",
        )
        self.db.add(self.admin_role)
        self.db.commit()
        self.db.refresh(self.admin_role)
        self.user.roles.append(self.admin_role)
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

    def test_profile_uses_database_user_fields(self) -> None:
        self.user.email = "database@example.com"
        self.user.full_name = "Database Name"
        self.db.commit()
        self.db.refresh(self.user)

        profile = read_profile(current_user=self.user)

        self.assertEqual(profile.email, "database@example.com")
        self.assertEqual(profile.display_name, "Database Name")
        self.assertEqual(profile.roles, ["admin"])

    def test_admin_role_authorizes_admin_dependency(self) -> None:
        dependency = require_role("admin")

        authorized_user = dependency(current_user=self.user)

        self.assertEqual(authorized_user.id, self.user.id)

    def test_missing_permission_is_forbidden(self) -> None:
        dependency = require_permission("users.delete")

        with self.assertRaises(HTTPException) as raised:
            dependency(current_user=self.user)

        self.assertEqual(raised.exception.status_code, 403)

    def test_registration_assigns_default_user_role(self) -> None:
        default_role = Role(
            name="user",
            description="Standard authenticated user",
        )
        self.db.add(default_role)
        self.db.commit()

        registered_user = register_user(
            self.db,
            UserRegister(
                email="new-user@example.com",
                username="new-user",
                password="a-strong-password",
            ),
        )

        self.assertEqual(
            [role.name for role in registered_user.roles],
            ["user"],
        )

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

        self.assertEqual(first_response.message, "Successfully Logged out")
        self.assertEqual(second_response.message, "Successfully Logged out")
        self.assertEqual(revoked_count, 1)


if __name__ == "__main__":
    unittest.main()
