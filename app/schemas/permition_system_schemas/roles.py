import datetime

from pydantic import BaseModel, field_validator, Field

from app.schemas import validate_id_as_uuid, SimpleResponse
from app.schemas.permition_system_schemas.permissions import PermissionOut


class CreateRole(BaseModel):
    code: str = Field(
        ...,
        min_length=1,
        max_length=50,
        description="Unique code consisting of Latin letters only",
    )
    title: str = Field(
        ...,
        min_length=1,
        max_length=100,
        description="Title of the permission system role",
    )
    description: str | None = Field(
        None,
        max_length=255,
        description="Optional description of the permission system role",
    )
    permissions_ids: list[str] = Field(
        ...,
        description="List of permission IDs associated with the role",
    )

    @field_validator("permissions_ids", mode="before")
    @classmethod
    def validate_permissions_ids(cls, v: list[str]) -> list[str]:
        if not v or len(v) == 0:
            raise ValueError("permissions_ids must contain at least one permission ID")
        for permission_id in v:
            try:
                validate_id_as_uuid(v_id=permission_id)
            except ValueError:
                raise ValueError(f"Invalid permission ID: {permission_id}")
        return v


class RoleOut(BaseModel):
    id: str = Field(
        ...,
        description="Unique identifier of the permission system role",
    )
    code: str = Field(
        ...,
        description="Unique code of the permission system role",
    )
    title: str = Field(
        ...,
        description="Title of the permission system role",
    )
    description: str | None = Field(
        None,
        description="Optional description of the permission system role",
    )
    permissions: list[PermissionOut] = Field(
        ...,
        description="List of permission IDs associated with the role",
    )
    created_at: datetime.datetime = Field(
        ...,
        description="Timestamp when the role was created",
    )
    updated_at: datetime.datetime = Field(
        ...,
        description="Timestamp when the role was last updated",
    )

    @field_validator("id", mode="before")
    @classmethod
    def validate_id(cls, v: str) -> str:
        return validate_id_as_uuid(v_id=v)


class AddRoleToUser(BaseModel):
    user_id: str = Field(
        ...,
        description="Unique identifier of the user",
    )
    role_id: str = Field(
        ...,
        description="Unique identifier of the role to be added to the user",
    )

    @field_validator("user_id", "role_id", mode="before")
    @classmethod
    def validate_user_id(cls, v: str) -> str:
        return validate_id_as_uuid(v_id=v)


class RoleResponse(SimpleResponse):
    role: RoleOut = Field(
        ...,
        description="Permission system role details",
    )


class RolesResponse(SimpleResponse):
    roles: list[RoleOut] = Field(
        ...,
        description="List of permission system roles",
    )
