"""seeding admin

Revision ID: 444506f0d7bb
Revises: 264b65c47009
Create Date: 2025-12-22 17:24:29.779845

"""
import uuid
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa

from app.core.config import ADMIN_AUTO_CREATED_EMAIL, ADMIN_AUTO_CREATED_PASSWORD
from app.core.security import PasswordUtils

# revision identifiers, used by Alembic.
revision: str = '444506f0d7bb'
down_revision: Union[str, Sequence[str], None] = '264b65c47009'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


perm_sys_actions_table = sa.table(
    "perm_sys_actions",
    sa.column("id", sa.UUID),
    sa.column("code", sa.String),
    sa.column("title", sa.String),
    sa.column("description", sa.String),
)
perm_sys_objects_table = sa.table(
    "perm_sys_objects",
    sa.column("id", sa.UUID),
    sa.column("code", sa.String),
    sa.column("title", sa.String),
    sa.column("description", sa.String),
)
perm_sys_permissions_table = sa.table(
    "perm_sys_permissions",
    sa.column("id", sa.UUID),
    sa.column("action_id", sa.UUID),
    sa.column("object_id", sa.UUID),
)
perm_sys_roles_table = sa.table(
    "perm_sys_roles",
    sa.column("id", sa.UUID),
    sa.column("code", sa.String),
    sa.column("title", sa.String),
    sa.column("description", sa.String),
)
perm_sys_roles_permissions_assignment_table = sa.table(
    "perm_sys_roles_permissions_assignment",
    sa.column("role_id", sa.UUID),
    sa.column("permission_id", sa.UUID),
)
perm_sys_roles_users_assignment_table = sa.table(
    "perm_sys_roles_users_assignment",
    sa.column("role_id", sa.UUID),
    sa.column("user_id", sa.UUID),
)
users_table = sa.table(
    "users",
    sa.column("id", sa.UUID),
    sa.column("email", sa.String),
    sa.column("name", sa.String),
    sa.column("surname", sa.String),
    sa.column("patronymic", sa.String),
    sa.column("hashed_password", sa.String),
    sa.column("is_active", sa.Boolean),
)



def upgrade() -> None:
    """Upgrade schema."""
    actions = [
        {"id": uuid.uuid4(), "code": "create", "title": "Создание"},
        {"id": uuid.uuid4(), "code": "read", "title": "Read"},
        {"id": uuid.uuid4(), "code": "update", "title": "Update"},
        {"id": uuid.uuid4(), "code": "delete", "title": "Delete"},
        {"id": uuid.uuid4(), "code": "assign", "title": "Назначение"},
    ]
    op.bulk_insert(perm_sys_actions_table, actions)

    objects = [
        {"id": uuid.uuid4(), "code": "action", "title": "Действия"},
        {"id": uuid.uuid4(), "code": "object", "title": "Объекты"},
        {"id": uuid.uuid4(), "code": "permission", "title": "Разрешения"},
        {"id": uuid.uuid4(), "code": "role", "title": "Роли"},
    ]
    op.bulk_insert(perm_sys_objects_table, objects)

    permissions = [
        {"id": uuid.uuid4(), "action_id": action["id"], "object_id": obj["id"]}
        for action in actions
        for obj in objects
    ]
    op.bulk_insert(perm_sys_permissions_table, permissions)

    admin_role_id = uuid.uuid4()
    admin_role = {"id": admin_role_id, "code": "admin", "title": "Администратор",
                  "description": "Администратор системы"}
    op.bulk_insert(perm_sys_roles_table, [admin_role])

    role_permissions = [
        {"role_id": admin_role_id, "permission_id": perm["id"]}
        for perm in permissions
    ]
    op.bulk_insert(perm_sys_roles_permissions_assignment_table, role_permissions)

    admin_user_id = uuid.uuid4()
    admin_user = {
        "id": admin_user_id,
        "email": ADMIN_AUTO_CREATED_EMAIL,
        "name": "Admin",
        "surname": "Adminovich",
        "patronymic": "Adminovich",
        "hashed_password": PasswordUtils.hash_password(ADMIN_AUTO_CREATED_PASSWORD)[0],
        "is_active": True,
    }
    op.bulk_insert(users_table, [admin_user])

    role_user_assignment = {"role_id": admin_role_id, "user_id": admin_user_id}
    op.bulk_insert(perm_sys_roles_users_assignment_table, [role_user_assignment])


def downgrade() -> None:
    """Downgrade schema."""
    op.execute("DELETE FROM perm_sys_roles_users_assignment WHERE user_id IN (SELECT id FROM users WHERE email = '{}')".format(ADMIN_AUTO_CREATED_EMAIL))
    op.execute("DELETE FROM users WHERE email = '{}'".format(ADMIN_AUTO_CREATED_EMAIL))
    op.execute("DELETE FROM perm_sys_roles_permissions_assignment WHERE role_id IN (SELECT id FROM perm_sys_roles WHERE code = 'admin')")
    op.execute("DELETE FROM perm_sys_roles WHERE code = 'admin'")
    op.execute("DELETE FROM perm_sys_permissions WHERE id IN (SELECT permission_id FROM perm_sys_roles_permissions_assignment WHERE role_id IN (SELECT id FROM perm_sys_roles WHERE code = 'admin'))")
    op.execute("DELETE FROM perm_sys_objects WHERE code IN ('action', 'object', 'permission', 'role')")
    op.execute("DELETE FROM perm_sys_actions WHERE code IN ('create', 'read', 'update', 'delete', 'assign')")
