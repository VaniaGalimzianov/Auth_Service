import uuid

from sqlalchemy import text, ForeignKey, UniqueConstraint
from sqlalchemy.dialects.postgresql import UUID as PG_UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base
from app.database.models import TimestampMixin


class PermSysRemovedPermissionsUser(Base, TimestampMixin):
    __tablename__ = "perm_sys_removed_permissions_user"
    __table_args__ = (
        UniqueConstraint(
            "user_id",
            "permission_id",
            name="uq_perm_sys_removed_permissions_user_user_id_permission_id",
        ),
    )

    id: Mapped[uuid.UUID] = mapped_column(
        PG_UUID(as_uuid=True),
        primary_key=True,
        server_default=text("gen_random_uuid()"),
    )
    user_id: Mapped[uuid.UUID] = mapped_column(
        PG_UUID(as_uuid=True),
        ForeignKey("users.id", name="perm_sys_removed_permissions_user_user_id_fkey", ondelete="CASCADE"),
        nullable=False,
    )
    permission_id: Mapped[uuid.UUID] = mapped_column(
        PG_UUID(as_uuid=True),
        ForeignKey("perm_sys_permissions.id",
                   name="perm_sys_removed_permissions_user_permission_id_fkey",
                   ondelete="CASCADE"),
        nullable=False,
    )

    permission = relationship("PermSysPermissions", back_populates="removed_from_users")
    user = relationship("User", back_populates="removed_permissions")
