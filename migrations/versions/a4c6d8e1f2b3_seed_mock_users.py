"""seed initial users

Revision ID: a4c6d8e1f2b3
Revises: f7a2b9c3d1e4
"""
from typing import Sequence, Union

from alembic import op
from pwdlib import PasswordHash
import sqlalchemy as sa


revision: str = "a4c6d8e1f2b3"
down_revision: Union[str, Sequence[str], None] = "f7a2b9c3d1e4"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


INITIAL_PASSWORD = "Password123!"

users_table = sa.table(
    "users",
    sa.column("id", sa.Integer()),
    sa.column("email", sa.String()),
    sa.column("username", sa.String()),
    sa.column("full_name", sa.String()),
    sa.column("hashed_password", sa.String()),
    sa.column("is_active", sa.Boolean()),
    sa.column("is_verified", sa.Boolean()),
)

roles_table = sa.table(
    "roles",
    sa.column("id", sa.Integer()),
    sa.column("name", sa.String()),
    sa.column("description", sa.String()),
)

permissions_table = sa.table(
    "permissions",
    sa.column("id", sa.Integer()),
    sa.column("name", sa.String()),
    sa.column("description", sa.String()),
)

user_roles_table = sa.table(
    "user_roles",
    sa.column("user_id", sa.Integer()),
    sa.column("role_id", sa.Integer()),
)

role_permissions_table = sa.table(
    "role_permissions",
    sa.column("role_id", sa.Integer()),
    sa.column("permission_id", sa.Integer()),
)


def upgrade() -> None:
    bind = op.get_bind()

    viewer_role = bind.execute(
        sa.select(roles_table.c.id).where(roles_table.c.name == "viewer")
    ).first()
    if viewer_role is None:
        bind.execute(
            roles_table.insert().values(
                name="viewer",
                description="Read-only profile access",
            )
        )
        viewer_role_id = bind.execute(
            sa.select(roles_table.c.id).where(roles_table.c.name == "viewer")
        ).scalar_one()
    else:
        viewer_role_id = viewer_role.id

    profile_read_id = bind.execute(
        sa.select(permissions_table.c.id).where(
            permissions_table.c.name == "profile.read"
        )
    ).scalar_one()

    mapping_exists = bind.execute(
        sa.select(role_permissions_table.c.role_id).where(
            sa.and_(
                role_permissions_table.c.role_id == viewer_role_id,
                role_permissions_table.c.permission_id == profile_read_id,
            )
        )
    ).first()
    if mapping_exists is None:
        bind.execute(
            role_permissions_table.insert().values(
                role_id=viewer_role_id,
                permission_id=profile_read_id,
            )
        )

    hashed_password = PasswordHash.recommended().hash(INITIAL_PASSWORD)
    initial_users = (
        ("admin@example.com", "admin", "System Admin", "admin"),
        ("user@example.com", "user", "Standard User", "user"),
        ("viewer@example.com", "viewer", "Profile Viewer", "viewer"),
    )

    for email, username, full_name, role_name in initial_users:
        user_id = bind.execute(
            sa.select(users_table.c.id).where(
                sa.or_(
                    users_table.c.email == email,
                    users_table.c.username == username,
                )
            )
        ).scalar()

        if user_id is None:
            bind.execute(
                users_table.insert().values(
                    email=email,
                    username=username,
                    full_name=full_name,
                    hashed_password=hashed_password,
                    is_active=True,
                    is_verified=True,
                )
            )
            user_id = bind.execute(
                sa.select(users_table.c.id).where(users_table.c.email == email)
            ).scalar_one()
        else:
            bind.execute(
                users_table.update()
                .where(users_table.c.id == user_id)
                .values(
                    email=email,
                    username=username,
                    full_name=full_name,
                    hashed_password=hashed_password,
                    is_active=True,
                    is_verified=True,
                )
            )

        role_id = bind.execute(
            sa.select(roles_table.c.id).where(roles_table.c.name == role_name)
        ).scalar_one()
        assignment_exists = bind.execute(
            sa.select(user_roles_table.c.user_id).where(
                sa.and_(
                    user_roles_table.c.user_id == user_id,
                    user_roles_table.c.role_id == role_id,
                )
            )
        ).first()
        if assignment_exists is None:
            bind.execute(
                user_roles_table.insert().values(
                    user_id=user_id,
                    role_id=role_id,
                )
            )


def downgrade() -> None:
    bind = op.get_bind()

    mock_emails = (
        "admin@example.com",
        "user@example.com",
        "viewer@example.com",
    )
    user_ids = bind.execute(
        sa.select(users_table.c.id).where(users_table.c.email.in_(mock_emails))
    ).scalars()
    user_id_list = list(user_ids)

    if user_id_list:
        bind.execute(
            user_roles_table.delete().where(
                user_roles_table.c.user_id.in_(user_id_list)
            )
        )
        bind.execute(
            users_table.delete().where(users_table.c.id.in_(user_id_list))
        )

    viewer_role_id = bind.execute(
        sa.select(roles_table.c.id).where(roles_table.c.name == "viewer")
    ).scalar()
    if viewer_role_id is not None:
        bind.execute(
            role_permissions_table.delete().where(
                role_permissions_table.c.role_id == viewer_role_id
            )
        )
        bind.execute(
            roles_table.delete().where(roles_table.c.id == viewer_role_id)
        )
