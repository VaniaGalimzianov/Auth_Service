import uuid

from sqlalchemy import text, String
from sqlalchemy.dialects.postgresql import UUID as PG_UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base
from app.database.models import TimestampMixin


class PermSysRoles(Base, TimestampMixin):
    __tablename__ = "perm_sys_roles"

    id: Mapped[uuid.UUID] = mapped_column(
        PG_UUID(as_uuid=True),
        primary_key=True,
        server_default=text("gen_random_uuid()"),
    )
    code: Mapped[str] = mapped_column(
        String(50),
        nullable=False,
        unique=True,
    )
    title: Mapped[str] = mapped_column(
        String(100),
        nullable=False,
    )
    description: Mapped[str] = mapped_column(
        String(255),
        nullable=True,
    )

    permissions = relationship(
        "PermSysPermissions",
        secondary="perm_sys_roles_permissions_assignment",
        back_populates="roles",
    )
    users = relationship(
        "User",
        secondary="perm_sys_roles_users_assignment",
        back_populates="roles",
    )
