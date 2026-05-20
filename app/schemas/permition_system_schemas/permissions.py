import datetime
from typing import Any

from pydantic import Field, BaseModel, field_validator

from app.schemas import validate_id_as_uuid, SimpleResponse
from app.schemas.permition_system_schemas.objects import ObjectOut
from app.schemas.permition_system_schemas.actions import ActionOut


class CreatePermission(BaseModel):
    action_id: str = Field(
        ...,
        description="ID of the action associated with the permission",
    )
    object_id: str = Field(
        ...,
        description="ID of the object associated with the permission",
    )

    @field_validator("action_id", "object_id", mode="before")
    @classmethod
    def validate_id(cls, v: Any) -> str:
        """Validate that ID is a valid UUIDv4 string"""
        return validate_id_as_uuid(v_id=v)


class PermissionOut(BaseModel):
    id: str = Field(
        ...,
        description="Unique identifier of the permission",
    )
    action: ActionOut = Field(
        ...,
        description="ID of the action associated with the permission",
    )
    object: ObjectOut = Field(
        ...,
        description="ID of the object associated with the permission",
    )
    created_at: datetime.datetime = Field(
        ...,
        description="Timestamp when the permission was created",
    )
    updated_at: datetime.datetime = Field(
        ...,
        description="Timestamp when the permission was last updated",
    )

    @field_validator("id", mode="before")
    @classmethod
    def validate_id(cls, v: Any) -> str:
        """Validate that ID is a valid UUIDv4 string"""
        return validate_id_as_uuid(v_id=v)


class PermissionResponse(SimpleResponse):
    permission: PermissionOut = Field(
        ...,
        description="Permission details",
    )


class PermissionsResponse(SimpleResponse):
    permissions: list[PermissionOut] = Field(
        ...,
        description="List of permissions",
    )


class RemovePermissionForUser(BaseModel):
    user_id: str = Field(
        ...,
        description="ID of the user from whom the permission will be removed",
    )
    permission_id: str = Field(
        ...,
        description="ID of the permission to be removed",
    )

    @field_validator("user_id", "permission_id", mode="before")
    @classmethod
    def validate_id(cls, v: Any) -> str:
        """Validate that ID is a valid UUIDv4 string"""
        return validate_id_as_uuid(v_id=v)
