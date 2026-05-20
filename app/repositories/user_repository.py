from fastapi import Depends
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.core.config import lprint
from app.database import User, get_async_session, RefreshTokens
from app.database import PermSysRoles, PermSysPermissions
from app.schemas import UserWithPassword, UserOut, UserRegister, UserUpdateProfile


async def get_user_repo(session: AsyncSession = Depends(get_async_session)):
    return UserRepository(session)


class UserRepository:
    def __init__(self, session: AsyncSession):
        self.session = session

    async def get_user_by_email(self, email: str) -> UserWithPassword | None:
        result = await self.session.execute(
            select(User)
            .where(User.email == email)
        )
        user = result.scalars().first()
        if user:
            lprint.info("User found by email:", user.email)
            return UserWithPassword.model_validate(user, from_attributes=True)
        return None

    async def get_user_by_id(self, user_id: str) -> UserWithPassword | None:
        result = await self.session.execute(
            select(User)
            .where(User.id == user_id)
        )
        user = result.scalars().first()
        if user:
            lprint.info("User found by ID:", user.id)
            return UserWithPassword.model_validate(
                user,
                from_attributes=True,
            )
        return None

    async def create_user(self, user_data: UserRegister, hashed_password: str) -> UserOut | None:
        user_dict = user_data.model_dump(exclude={"password", "password_confirm"})
        user_dict["hashed_password"] = hashed_password
        new_user = User(**user_dict)
        self.session.add(new_user)
        try:
            await self.session.commit()
            await self.session.refresh(new_user)
            lprint.info("New user created:", new_user.email)
            return UserOut.model_validate(new_user, from_attributes=True)
        except Exception as e:
            lprint.error(f"Error creating user {user_dict.get('email')}: {str(e)}")
            await self.session.rollback()
            return None

    async def update_user_info(self, user_data: UserUpdateProfile, user_id: str) -> UserOut | None:
        result = await self.session.execute(
            select(User)
            .where(User.id == user_id)
            .where(User.is_active.is_(True))
        )
        user = result.scalars().first()
        if not user:
            lprint.warning("User not found for update:", user_id)
            return None
        for field, value in user_data.model_dump(exclude_unset=True, mode="json").items():
            if getattr(user, field) != value:
                setattr(user, field, value)
        try:
            await self.session.commit()
            await self.session.refresh(user)
            lprint.info("User updated:", user.id)
            return UserOut.model_validate(user, from_attributes=True)
        except Exception as e:
            lprint.error(f"Error updating user {user_id}: {str(e)}")
            await self.session.rollback()
            return None

    async def update_user_password(self, user_id: str, new_hashed_password: str) -> bool:
        lprint.debug("Updating password for user:", user_id, "with new hashed password - ", new_hashed_password)
        result = await self.session.execute(
            select(User)
            .where(User.id == user_id)
            .where(User.is_active.is_(True))
        )
        user = result.scalars().first()
        if not user:
            lprint.warning("User not found for password update:", user_id)
            return False
        user.hashed_password = new_hashed_password
        try:
            await self.session.commit()
            lprint.info("User password updated:", user_id)
            return True
        except Exception as e:
            lprint.error(f"Error updating password for user {user_id}: {str(e)}")
            await self.session.rollback()
            return False

    async def soft_delete_user(self, user_id: str) -> bool:
        result = await self.session.execute(
            select(User)
            .where(User.id == user_id)
        )
        user = result.scalars().first()
        if not user:
            lprint.warning("User not found for soft delete:", user_id)
            return False
        user.is_active = False
        try:
            await self.session.commit()
            lprint.info("User soft deleted (deactivated):", user_id)
            return True
        except Exception as e:
            lprint.error(f"Error soft deleting user {user_id}: {str(e)}")
            await self.session.rollback()
            return False

    async def add_refresh_token(self, user_id: str, jti: str) -> bool:
        new_refresh_token = RefreshTokens(user_id=user_id, jti=jti)
        self.session.add(new_refresh_token)
        try:
            await self.session.commit()
            lprint.info("Refresh token added for user:", user_id)
            return True
        except Exception as e:
            lprint.error(f"Error adding refresh token for user {user_id}: {str(e)}")
            await self.session.rollback()
            return False

    async def is_refresh_token_valid(self, user_id: str, jti: str) -> bool:
        result = await self.session.execute(
            select(RefreshTokens)
            .where(RefreshTokens.user_id == user_id)
            .where(RefreshTokens.jti == jti)
            .where(RefreshTokens.is_revoked.is_(False))
        )
        token = result.scalars().first()
        is_valid = token is not None
        lprint.info(f"Refresh token validity for user {user_id} with jti {jti}: {is_valid}")
        return is_valid

    async def revoke_refresh_token(self, user_id: str, jti: str) -> bool:
        result = await self.session.execute(
            select(RefreshTokens)
            .where(RefreshTokens.user_id == user_id)
            .where(RefreshTokens.jti == jti)
        )
        token = result.scalars().first()
        if not token:
            lprint.warning(f"Refresh token not found for revocation for user {user_id} with jti {jti}")
            return False
        token.is_revoked = True
        try:
            await self.session.commit()
            lprint.info(f"Refresh token revoked for user {user_id} with jti {jti}")
            return True
        except Exception as e:
            lprint.error(f"Error revoking refresh token for user {user_id} with jti {jti}: {str(e)}")
            await self.session.rollback()
            return False

    async def revoke_all_refresh_tokens(self, user_id: str) -> bool:
        try:
            result = await self.session.execute(
                select(RefreshTokens)
                .where(RefreshTokens.user_id == user_id)
                .where(RefreshTokens.is_revoked.is_(False))
            )
            tokens = result.scalars().all()
            for token in tokens:
                token.is_revoked = True
            await self.session.commit()
            lprint.info(f"All refresh tokens revoked for user {user_id}")
            return True
        except Exception as e:
            lprint.error(f"Error revoking all refresh tokens for user {user_id}: {str(e)}")
            await self.session.rollback()
            return False

    async def get_user_permissions(self, user_id: str) -> list[str]:
        user_roles = await self.session.execute(
            select(User)
            .where(User.id == user_id)
            .options(
                selectinload(User.removed_permissions),
                selectinload(User.roles).selectinload(PermSysRoles.permissions).selectinload(PermSysPermissions.object),
                selectinload(User.roles).selectinload(PermSysRoles.permissions).selectinload(PermSysPermissions.action)
            )
        )
        user = user_roles.scalars().first()
        if not user:
            lprint.info(f"User not found for permissions retrieval: {user_id}")
            return []
        removed_permissions = list({str(perm.permission_id) for perm in user.removed_permissions})
        lprint.debug(removed_permissions)
        permissions = set()
        for role in user.roles:
            for perm in role.permissions:
                lprint.debug("Checking permission:", perm.id, str(perm.id) in removed_permissions)
                if str(perm.id) in removed_permissions:
                    continue
                permissions.add(f"{perm.object.code}:{perm.action.code}")
        return list(permissions)
