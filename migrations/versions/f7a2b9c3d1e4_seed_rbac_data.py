"""seed initial roles and permissions

Revision ID: f7a2b9c3d1e4
Revises: e3b8c1d4a2f7
"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


revision: str = "f7a2b9c3d1e4"
down_revision: Union[str, Sequence[str], None] = "e3b8c1d4a2f7"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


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

role_permissions_table = sa.table(
    "role_permissions",
    sa.column("role_id", sa.Integer()),
    sa.column("permission_id", sa.Integer()),
)


SEED_ROLES = (
    ("admin", "Full system administration access"),
    ("user", "Standard authenticated user"),
)

SEED_PERMISSIONS = (
    ("users.read", "View users"),
    ("users.create", "Create users"),
    ("users.update", "Update users"),
    ("users.delete", "Deactivate users"),
    ("profile.read", "View own profile"),
    ("profile.update", "Update own profile"),
    ("roles.manage", "Manage roles"),
    ("permissions.manage", "Manage permissions"),
)


def _insert_missing(table, rows, name_column) -> None:
    bind = op.get_bind()
    for name, description in rows:
        exists = bind.execute(
            sa.select(name_column).where(name_column == name)
        ).first()
        if exists is None:
            bind.execute(
                table.insert().values(name=name, description=description)
            )


def upgrade() -> None:
    _insert_missing(
        roles_table,
        SEED_ROLES,
        roles_table.c.name,
    )
    _insert_missing(
        permissions_table,
        SEED_PERMISSIONS,
        permissions_table.c.name,
    )

    bind = op.get_bind()
    admin_role_id = bind.execute(
        sa.select(roles_table.c.id).where(roles_table.c.name == "admin")
    ).scalar_one()
    user_role_id = bind.execute(
        sa.select(roles_table.c.id).where(roles_table.c.name == "user")
    ).scalar_one()

    permission_ids = {
        name: bind.execute(
            sa.select(permissions_table.c.id).where(
                permissions_table.c.name == name
            )
        ).scalar_one()
        for name, _ in SEED_PERMISSIONS
    }

    admin_permission_ids = set(permission_ids.values())
    user_permission_ids = {
        permission_ids["profile.read"],
        permission_ids["profile.update"],
    }

    for role_id, permission_id_set in (
        (admin_role_id, admin_permission_ids),
        (user_role_id, user_permission_ids),
    ):
        for permission_id in permission_id_set:
            exists = bind.execute(
                sa.select(role_permissions_table.c.role_id).where(
                    sa.and_(
                        role_permissions_table.c.role_id == role_id,
                        role_permissions_table.c.permission_id == permission_id,
                    )
                )
            ).first()
            if exists is None:
                bind.execute(
                    role_permissions_table.insert().values(
                        role_id=role_id,
                        permission_id=permission_id,
                    )
                )


def downgrade() -> None:
    bind = op.get_bind()

    role_rows = bind.execute(
        sa.select(roles_table.c.id).where(
            roles_table.c.name.in_(("admin", "user"))
        )
    ).scalars()
    role_ids = list(role_rows)

    permission_rows = bind.execute(
        sa.select(permissions_table.c.id).where(
            permissions_table.c.name.in_(
                [name for name, _ in SEED_PERMISSIONS]
            )
        )
    ).scalars()
    permission_ids = list(permission_rows)

    if role_ids and permission_ids:
        bind.execute(
            role_permissions_table.delete().where(
                sa.and_(
                    role_permissions_table.c.role_id.in_(role_ids),
                    role_permissions_table.c.permission_id.in_(permission_ids),
                )
            )
        )

    bind.execute(
        permissions_table.delete().where(
            permissions_table.c.name.in_(
                [name for name, _ in SEED_PERMISSIONS]
            )
        )
    )
    bind.execute(
        roles_table.delete().where(
            roles_table.c.name.in_(("admin", "user"))
        )
    )
