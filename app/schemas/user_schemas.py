import datetime
from typing import Any

from email_validator import validate_email, EmailNotValidError
from pydantic import BaseModel, Field, field_validator

from app.schemas import SimpleResponse, validate_id_as_uuid


class UserTokenData(BaseModel):
    id: str = Field(
        ...,
        description="Unique identifier of the user in UUIDv4 format"
    )
    is_active: bool = Field(
        ...,
        description="Indicates if the user is active"
    )
    permissions: str = Field(
        ...,
        description="Permissions assigned to the user, represented as a string (e.g., 'panel:read;panel:write')"
    )

    @field_validator("id", mode="before")
    @classmethod
    def validate_id(cls, v: Any) -> str:
        """Validate that ID is a valid UUIDv4 string"""
        return validate_id_as_uuid(v_id=v)

    @field_validator("permissions")
    @classmethod
    def validate_permissions(cls, permissions: str) -> str:
        """Validate that permissions is a semicolon-separated string"""
        if not isinstance(permissions, str):
            raise ValueError("Permissions must be a string")
        if len(permissions.split(";")) >= 2:
            for perm in permissions.split(";"):
                if not perm:
                    raise ValueError("Permissions string contains empty permission")
                if len(perm.split(":")) != 2:
                    raise ValueError(f"Invalid permission format: {perm}")
        return permissions


class UserOut(BaseModel):
    id: str = Field(
        ...,
        description="Unique identifier of the user in UUIDv4 format"
    )
    email: str = Field(
        ...,
        description="Email address of the user"
    )
    name: str = Field(
        ...,
        description="First name of the user"
    )
    surname: str = Field(
        ...,
        description="Surname of the user"
    )
    patronymic: str | None = Field(
        None,
        description="Patronymic of the user"
    )
    is_active: bool = Field(
        ...,
        description="Indicates if the user is active"
    )

    @field_validator("id", mode="before")
    @classmethod
    def validate_id(cls, v: Any) -> str:
        """Validate that ID is a valid UUIDv4 string"""
        return validate_id_as_uuid(v_id=v)

    @field_validator("email")
    @classmethod
    def validate_email(cls, email: str) -> str:
        """Validate email and normalize it"""
        try:
            email_info = validate_email(email, check_deliverability=False)
            email = email_info.normalized
        except EmailNotValidError as e:
            raise ValueError(f"Invalid email format: {e}")
        except Exception as e:
            raise ValueError(f"Error validating email: {e}")
        return email


class UserWithPassword(UserOut):
    hashed_password: str = Field(
        ...,
        description="Hashed password of the user"
    )
    created_at: datetime.datetime = Field(
        ...,
        description="Timestamp when the user was created"
    )
    updated_at: datetime.datetime = Field(
        ...,
        description="Timestamp when the user was last updated"
    )


class UserRegister(BaseModel):
    email: str = Field(
        ...,
        min_length=5,
        max_length=255,
        description="Email address of the user"
    )
    password: str = Field(
        ...,
        min_length=6,
        max_length=255,
        description="Password of the user"
    )
    password_confirm: str = Field(
        ...,
        min_length=6,
        max_length=255,
        description="Password confirmation"
    )
    name: str = Field(
        ...,
        min_length=1,
        max_length=255,
        description="First name of the user"
    )
    surname: str = Field(
        ...,
        min_length=1,
        max_length=255,
        description="Surname of the user"
    )
    patronymic: str | None = Field(
        None,
        min_length=1,
        max_length=255,
        description="Patronymic of the user"
    )

    @field_validator("email")
    @classmethod
    def validate_email(cls, email: str) -> str:
        """Validate email and normalize it"""
        try:
            email_info = validate_email(email, check_deliverability=False)
            email = email_info.normalized
        except EmailNotValidError as e:
            raise ValueError(f"Invalid email format: {e}")
        except Exception as e:
            raise ValueError(f"Error validating email: {e}")
        return email

    @field_validator("password_confirm")
    @classmethod
    def passwords_match(cls, v: str, info: Any) -> str:
        """Validate that password and password_confirm match"""
        password = info.data.get("password")
        if password != v:
            raise ValueError("Passwords do not match")
        return v


class UserLogin(BaseModel):
    email: str = Field(
        ...,
        min_length=3,
        max_length=50,
        description="Login name of the user"
    )
    password: str = Field(
        ...,
        min_length=6,
        max_length=128,
        description="Password of the user"
    )

    @field_validator("email")
    @classmethod
    def validate_email(cls, email: str) -> str:
        """Validate email and normalize it"""
        try:
            email_info = validate_email(email, check_deliverability=False)
            email = email_info.normalized
        except EmailNotValidError as e:
            raise ValueError(f"Invalid email format: {e}")
        except Exception as e:
            raise ValueError(f"Error validating email: {e}")
        return email


class UserLogout(BaseModel):
    refresh_token: str = Field(
        ...,
        description="JWT refresh token to be revoked"
    )


class UserUpdateProfile(BaseModel):
    email: str | None = Field(
        None,
        min_length=5,
        max_length=255,
        description="Email address of the user"
    )
    name: str | None = Field(
        None,
        min_length=1,
        max_length=255,
        description="First name of the user"
    )
    surname: str | None = Field(
        None,
        min_length=1,
        max_length=255,
        description="Surname of the user"
    )
    patronymic: str | None = Field(
        None,
        min_length=1,
        max_length=255,
        description="Patronymic of the user"
    )

    @field_validator("email")
    @classmethod
    def validate_email(cls, email: str) -> str:
        """Validate email and normalize it"""
        try:
            email_info = validate_email(email, check_deliverability=False)
            email = email_info.normalized
        except EmailNotValidError as e:
            raise ValueError(f"Invalid email format: {e}")
        except Exception as e:
            raise ValueError(f"Error validating email: {e}")
        return email


class UserUpdatePassword(BaseModel):
    old_password: str = Field(
        ...,
        min_length=6,
        max_length=128,
        description="Current password of the user"
    )
    new_password: str = Field(
        ...,
        min_length=6,
        max_length=128,
        description="New password of the user"
    )
    new_password_confirm: str = Field(
        ...,
        min_length=6,
        max_length=128,
        description="New password confirmation"
    )

    @field_validator("new_password_confirm")
    @classmethod
    def passwords_match(cls, v: str, info: Any) -> str:
        """Validate that new_password and new_password_confirm match"""
        new_password = info.data.get("new_password")
        if new_password != v:
            raise ValueError("New passwords do not match")
        return v


class LoginUserResponse(SimpleResponse):
    access_token: str = Field(
        ...,
        description="JWT access token for authenticated requests"
    )
    refresh_token: str | None = Field(
        None,
        description="JWT refresh token to obtain new access tokens"
    )
    token_type: str = Field(
        ...,
        description="Type of the token, typically 'bearer'"
    )
    user_id: str = Field(
        ...,
        description="Unique identifier of the user in UUIDv4 format"
    )

    @field_validator("user_id", mode="before")
    @classmethod
    def validate_user_id(cls, v: Any) -> str:
        """Validate that user_id is a valid UUIDv4 string"""
        return validate_id_as_uuid(v_id=v)


class ProfileUserResponse(SimpleResponse):
    user: UserOut = Field(
        ...,
        description="Profile information of the user"
    )
