from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException

from app.core.security import get_user_info_by_token
from app.repositories import UserRepository, get_user_repo
from app.schemas import UserUpdateProfile, UserTokenData, ProfileUserResponse, SimpleResponse, UserUpdatePassword
from app.services import UserService

router = APIRouter(
    tags=["user"],
    responses={404: {"description": "Not found"}},
)


@router.get("/", response_model=ProfileUserResponse)
async def get_current_user_profile(
        current_user: Annotated[UserTokenData, Depends(get_user_info_by_token)],
        user_repo: UserRepository = Depends(get_user_repo),
):
    """Получение информации о текущем пользователе"""
    user = await UserService.get_user_profile(user_id=current_user.id, user_repo=user_repo)
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    if not user.is_active:
        raise HTTPException(status_code=403, detail="User is inactive")
    return {
        "status": True,
        "message": "User profile fetched successfully",
        "user": user.model_dump(mode="json"),
    }


@router.patch("/", response_model=ProfileUserResponse)
async def update_current_user(
        user_data: UserUpdateProfile,
        current_user: Annotated[UserTokenData, Depends(get_user_info_by_token)],
        user_repo: UserRepository = Depends(get_user_repo),
):
    """Обновление информации о текущем пользователе"""
    user = await UserService.update_user_profile(
        user_id=current_user.id,
        user_data=user_data,
        user_repo=user_repo,
    )
    if not user:
        raise HTTPException(status_code=404, detail="User not found or update failed")
    return {
        "status": True,
        "message": "User updated successfully",
        "user": user.model_dump(mode="json"),
    }


@router.patch("/change_password", response_model=SimpleResponse)
async def change_current_user_password(
        password_data: UserUpdatePassword,
        current_user: Annotated[UserTokenData, Depends(get_user_info_by_token)],
        user_repo: UserRepository = Depends(get_user_repo),
):
    """Изменение пароля текущего пользователя"""
    res = await UserService.change_user_password(
        user_id=current_user.id,
        password_info=password_data,
        user_repo=user_repo,
    )
    if not res:
        raise HTTPException(status_code=400, detail="Password change failed")
    return {
        "status": True,
        "message": "Password changed successfully",
    }


@router.delete("/", response_model=SimpleResponse)
async def soft_delete_current_user(
        current_user: Annotated[UserTokenData, Depends(get_user_info_by_token)],
        user_repo: UserRepository = Depends(get_user_repo),
):
    """Мягкое удаление (деактивация) текущего пользователя"""
    success = await UserService.soft_delete_user(
        user_id=current_user.id,
        user_repo=user_repo,
    )
    if not success:
        raise HTTPException(status_code=500, detail="Failed to deactivate user")
    return {
        "status": True,
        "message": "User deactivated successfully",
    }
