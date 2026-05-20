import uuid

from sqlalchemy import text, ForeignKey, UniqueConstraint
from sqlalchemy.dialects.postgresql import UUID as PG_UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base
from app.database.models import TimestampMixin


class PermSysPermissions(Base, TimestampMixin):
    __tablename__ = "perm_sys_permissions"
    __table_args__ = (
        UniqueConstraint(
            "action_id",
            "object_id",
            name="uq_perm_sys_permissions_action_id_object_id",
        ),
    )

    id: Mapped[uuid.UUID] = mapped_column(
        PG_UUID(as_uuid=True),
        primary_key=True,
        server_default=text("gen_random_uuid()"),
    )
    action_id: Mapped[uuid.UUID] = mapped_column(
        PG_UUID(as_uuid=True),
        ForeignKey("perm_sys_actions.id", name="perm_sys_permissions_action_id_fkey", ondelete="CASCADE"),
        nullable=False,
    )
    object_id: Mapped[uuid.UUID] = mapped_column(
        PG_UUID(as_uuid=True),
        ForeignKey("perm_sys_objects.id", name="perm_sys_permissions_object_id_fkey", ondelete="CASCADE"),
        nullable=False,
    )

    action = relationship("PermSysActions", back_populates="permissions")
    object = relationship("PermSysObjects", back_populates="permissions")
    removed_from_users = relationship("PermSysRemovedPermissionsUser", back_populates="permission")
    roles = relationship(
        "PermSysRoles",
        secondary="perm_sys_roles_permissions_assignment",
        back_populates="permissions",
    )
