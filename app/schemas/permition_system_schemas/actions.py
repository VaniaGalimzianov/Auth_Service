import datetime
import string
from typing import Any

from pydantic import BaseModel, field_validator, Field

from app.schemas import validate_id_as_uuid, SimpleResponse


class CreateAction(BaseModel):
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
        description="Title of the permission system action",
    )
    description: str | None = Field(
        None,
        max_length=255,
        description="Optional description of the permission system action",
    )

    @field_validator("code")
    @classmethod
    def validate_code(cls, code: str) -> str:
        if not all(letter in string.ascii_letters for letter in code):
            raise ValueError("Code must contain only Latin letters")
        return code


class ActionOut(BaseModel):
    id: str = Field(
        ...,
        description="Unique identifier of the permission system action",
    )
    code: str = Field(
        ...,
        description="Unique code of the permission system action",
    )
    title: str = Field(
        ...,
        description="Title of the permission system action",
    )
    description: str | None = Field(
        None,
        description="Optional description of the permission system action",
    )
    created_at: datetime.datetime = Field(
        ...,
        description="Timestamp when the action was created",
    )
    updated_at: datetime.datetime = Field(
        ...,
        description="Timestamp when the action was last updated",
    )

    @field_validator("id", mode="before")
    @classmethod
    def validate_id(cls, v: Any) -> str:
        """Validate that ID is a valid UUIDv4 string"""
        return validate_id_as_uuid(v_id=v)

    @field_validator("code")
    @classmethod
    def validate_code(cls, code: str) -> str:
        if not all(letter in string.ascii_letters for letter in code):
            raise ValueError("Code must contain only Latin letters")
        return code


class ActionResponse(SimpleResponse):
    action: ActionOut = Field(
        ...,
        description="Permission system action details",
    )


class ActionsResponse(SimpleResponse):
    actions: list[ActionOut] = Field(
        ...,
        description="List of permission system actions",
    )
