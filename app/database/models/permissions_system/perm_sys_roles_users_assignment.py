import uuid

from sqlalchemy import ForeignKey, PrimaryKeyConstraint
from sqlalchemy.dialects.postgresql import UUID as PG_UUID
from sqlalchemy.orm import Mapped, mapped_column

from app.database import Base


class PermSysRolesUsersAssignment(Base):
    __tablename__ = "perm_sys_roles_users_assignment"
    __table_args__ = (
        PrimaryKeyConstraint(
            "role_id",
            "user_id",
            name="pk_perm_sys_roles_users_assignment",
        ),
    )

    role_id: Mapped[uuid.UUID] = mapped_column(
        PG_UUID(as_uuid=True),
        ForeignKey("perm_sys_roles.id", name="perm_sys_roles_users_assignment_role_id_fkey", ondelete="CASCADE"),
        nullable=False,
    )
    user_id: Mapped[uuid.UUID] = mapped_column(
        PG_UUID(as_uuid=True),
        ForeignKey("users.id", name="perm_sys_roles_users_assignment_user_id_fkey", ondelete="CASCADE"),
        nullable=False,
    )
