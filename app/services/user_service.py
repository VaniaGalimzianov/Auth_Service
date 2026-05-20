from app.core.config import lprint
from app.core.security import PasswordUtils
from app.repositories import UserRepository
from app.schemas import UserOut, UserUpdateProfile, UserUpdatePassword


class UserService:
    @classmethod
    async def get_user_profile(cls, user_id: str, user_repo: UserRepository) -> UserOut | None:
        try:
            user = await user_repo.get_user_by_id(user_id=user_id)
            if not user:
                return None
            user_dict = user.model_dump(mode="json")
            user_out = UserOut.model_validate(user_dict)
            return user_out
        except Exception as e:
            lprint.error(f"Error fetching user profile for {user_id}: {str(e)}")
            return None

    @classmethod
    async def update_user_profile(cls, user_id: str,
                                  user_data: UserUpdateProfile, user_repo: UserRepository) -> UserOut | None:
        try:
            if user_data.email is not None:
                existing_user = await user_repo.get_user_by_email(email=user_data.email)
                if existing_user and str(existing_user.id) != user_id:
                    lprint.info(f"Email {user_data.email} is already in use by another user.")
                    return None
            updated_user = await user_repo.update_user_info(user_data=user_data, user_id=user_id)
            return updated_user
        except Exception as e:
            lprint.error(f"Error updating user {user_id}: {str(e)}")
            return None

    @classmethod
    async def change_user_password(cls, user_id: str,
                                   password_info: UserUpdatePassword, user_repo: UserRepository) -> bool:
        try:
            user = await user_repo.get_user_by_id(user_id=user_id)
            if not user or not user.is_active:
                return False
            if not PasswordUtils.verify_password(password=password_info.old_password, stored_hash=user.hashed_password):
                lprint.info("Old password does not match for user:", user_id)
                return False
            hashed_new_password = PasswordUtils.hash_password(password_info.new_password)[0]
            success = await user_repo.update_user_password(
                user_id=user_id,
                new_hashed_password=hashed_new_password
            )
            return success
        except Exception as e:
            lprint.error(f"Error changing password for user {user_id}: {str(e)}")
            return False

    @classmethod
    async def soft_delete_user(cls, user_id: str, user_repo: UserRepository) -> bool:
        try:
            res_revoking_tokens = await user_repo.revoke_all_refresh_tokens(user_id=user_id)
            if not res_revoking_tokens:
                lprint.warning(f"Failed to revoke refresh tokens for user {user_id} before soft delete.")
            success = await user_repo.soft_delete_user(user_id=user_id)
            return success
        except Exception as e:
            lprint.error(f"Error soft deleting user {user_id}: {str(e)}")
            return False
