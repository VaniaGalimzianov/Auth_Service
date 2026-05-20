import uuid

from app.core.config import lprint
from app.core.security import PasswordUtils, CreateJWTToken, decode_refresh_jwt_token
from app.repositories.user_repository import UserRepository
from app.schemas import UserTokenData, UserOut, UserRegister


class AuthService:
    @classmethod
    async def register_user(cls, data: UserRegister, user_repo: UserRepository) -> UserOut | None:
        try:
            user = await user_repo.get_user_by_email(email=data.email)
            if user:
                lprint.info(f"Registration: user already exists by {data.email=}")
                return None

            hashed_password = PasswordUtils.hash_password(data.password)[0]
            new_user = await user_repo.create_user(user_data=data, hashed_password=hashed_password)
            if not new_user:
                lprint.info(f"Registration failed for {data.email=}")
                return None
            lprint.info("User registered:", new_user.email)
            return new_user
        except Exception as e:
            lprint.error(f"Registration error for {data.email}: {e}")
            return None

    @classmethod
    async def authenticate_user(cls, email: str, password: str, user_repo: UserRepository) -> dict | None:
        try:
            user = await user_repo.get_user_by_email(email=email)
            if not user:
                lprint.info(f"Authenticate: user not found by {email=}")
                return None
            if not user.is_active:
                lprint.info(f"Authenticate: inactive user {email=}")
                return None
            if not PasswordUtils.verify_password(password=password, stored_hash=user.hashed_password):
                lprint.info(f"Authenticate: invalid password for user {email=}")
                return None
            lprint.debug("User authenticated:", email)

            access_token = await cls._create_access_token(user, user_repo)
            refresh_token = await cls._create_refresh_token(user_id=user.id, user_repo=user_repo)
            return {"user_id": str(user.id), "access_token": access_token, "refresh_token": refresh_token}
        except Exception as e:
            lprint.error(f"Authenticate error for {email=}: {e}")
            return None

    @staticmethod
    async def _create_access_token(user: UserOut, user_repo: UserRepository) -> str:
        user_permissions: list[str] = await user_repo.get_user_permissions(user_id=user.id)
        data = user.model_dump(mode="json")
        data["permissions"] = ";".join(user_permissions)
        payload = UserTokenData.model_validate(data)
        lprint.debug("Payload: ", payload)
        access_token = CreateJWTToken.create_access_token(data=payload)
        return access_token

    @staticmethod
    async def __gen_jti():
        return str(uuid.uuid4())

    @classmethod
    async def _create_refresh_token(cls, user_id: str, user_repo: UserRepository) -> str | None:
        jti = await cls.__gen_jti()

        refresh_token = CreateJWTToken.create_refresh_token(user_id=user_id, jti=jti)

        res = await user_repo.add_refresh_token(user_id=user_id, jti=jti)
        if not res:
            lprint.error("Failed to store refresh token for user:", user_id)
            return None
        return refresh_token

    @staticmethod
    async def decode_refresh_token(refresh_token: str) -> dict[str, str] | None:
        try:
            refresh_payload = decode_refresh_jwt_token(token=refresh_token)
            user_id = refresh_payload.get("sub")
            jti = refresh_payload.get("jti")
            if not user_id or not jti:
                lprint.info("Refresh token missing sub or jti")
                return None
            return {
                "user_id": user_id,
                "jti": jti,
            }
        except Exception as e:
            lprint.error(f"Error decoding refresh token={refresh_token}: {e}")
            return None

    @classmethod
    async def refresh_tokens(cls, refresh_token: str, user_repo: UserRepository) -> dict | None:
        try:
            refresh_payload = await cls.decode_refresh_token(refresh_token=refresh_token)
            if not refresh_payload:
                return None
            user_id, jti = refresh_payload["user_id"], refresh_payload["jti"]

            is_valid = await user_repo.is_refresh_token_valid(user_id=user_id, jti=jti)
            if not is_valid:
                lprint.info(f"Invalid refresh token for user {user_id}")
                return None

            user = await user_repo.get_user_by_id(user_id=user_id)
            if not user:
                lprint.info(f"User not found for refresh token: {user_id}")
                return None

            access_token = await cls._create_access_token(user, user_repo)
            new_refresh_token = await cls._create_refresh_token(user_id=user_id, user_repo=user_repo)
            revoke_old_refresh_token = await user_repo.revoke_refresh_token(user_id=user_id, jti=jti)
            if not revoke_old_refresh_token:
                lprint.warning(f"Failed to revoke old refresh token for user {user_id}, jti {jti}")
            return {"user_id": str(user.id), "access_token": access_token, "refresh_token": new_refresh_token}
        except Exception as e:
            lprint.error(f"Error refreshing tokens with token={refresh_token}: {e}")
            return None

    @classmethod
    async def logout_user(cls, refresh_token: str, user_repo: UserRepository) -> bool:
        try:
            refresh_payload = await cls.decode_refresh_token(refresh_token=refresh_token)
            if not refresh_payload:
                return False
            user_id, jti = refresh_payload["user_id"], refresh_payload["jti"]

            success = await user_repo.revoke_refresh_token(user_id=user_id, jti=jti)
            if success:
                lprint.info(f"User {user_id} logged out successfully")
            else:
                lprint.info(f"Failed to log out user {user_id}")
            return success
        except Exception as e:
            lprint.error(f"Error logging out with token={refresh_token}: {e}")
            return False
