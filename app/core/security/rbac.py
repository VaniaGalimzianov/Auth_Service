from fastapi import HTTPException, status
from functools import wraps

from app.core.config import lprint


class PermissionChecker:
    """Декоратор для проверки разрешений пользователя"""

    def __init__(self, permissions: list[str]):
        self.permissions = permissions  # Список необходимых разрешений

    def __call__(self, func):
        @wraps(func)
        async def wrapper(*args, **kwargs):
            # Получаем текущего пользователя
            current_user = kwargs.get("current_user")
            if not current_user:
                raise HTTPException(
                    status_code=status.HTTP_403_FORBIDDEN,
                    detail="Need authentication"
                )

            user_permissions = getattr(current_user, "permissions", "")
            if isinstance(user_permissions, str):
                user_permissions = user_permissions.split(";")
            else:
                raise HTTPException(
                    status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                    detail="User permissions format is invalid"
                )
            lprint.debug(f"PermissionChecker: {user_permissions=}")
            lprint.debug(f"PermissionChecker: {self.permissions=}")

            if not all(needed_permission in user_permissions for needed_permission in self.permissions):
                raise HTTPException(
                    status_code=status.HTTP_403_FORBIDDEN,
                    detail="Insufficient permissions to access"
                )
            return await func(*args, **kwargs)

        return wrapper
