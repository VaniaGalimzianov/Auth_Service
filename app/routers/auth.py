from typing import Annotated

from fastapi import APIRouter, HTTPException, Depends
from fastapi.security import OAuth2PasswordRequestForm

from app.core.security import get_user_info_by_token
from app.repositories import UserRepository, get_user_repo
from app.schemas import UserLogin, LoginUserResponse, UserRegister, SimpleResponse, UserTokenData, UserLogout
from app.services import AuthService

router = APIRouter(
    tags=["auth"],
    responses={404: {"description": "Not found"}},
)


@router.post("/register", response_model=SimpleResponse, status_code=201)
async def register(
        data: UserRegister,
        user_repo: UserRepository = Depends(get_user_repo),
):
    """Регистрация нового пользователя"""
    user = await AuthService.register_user(data=data, user_repo=user_repo)
    if not user:
        raise HTTPException(status_code=400, detail="Registration failed")
    return {
        "status": True,
        "message": "User registered successfully"
    }


@router.post("/login", response_model=LoginUserResponse)
async def login(
                # user_in: UserLogin,
                form_data: OAuth2PasswordRequestForm = Depends(),
                user_repo: UserRepository = Depends(get_user_repo)):
    """Вход пользователя по логину и паролю, получение access и refresh токенов"""
    user_in = UserLogin(
        email=form_data.username,
        password=form_data.password
    )
    res = await AuthService.authenticate_user(
        email=user_in.email,
        password=user_in.password,
        user_repo=user_repo
    )
    if not res:
        raise HTTPException(status_code=401, detail="Invalid credentials")

    return {
        "status": True,
        "message": "Login successful",
        "access_token": res["access_token"],
        "refresh_token": res["refresh_token"],
        "token_type": "bearer",
        "user_id": res["user_id"],
    }


@router.post("/logout", response_model=SimpleResponse)
async def logout(
        data: UserLogout,
        user_repo: UserRepository = Depends(get_user_repo),
):
    """Выход пользователя, аннулирование refresh токена"""
    status = await AuthService.logout_user(
        user_repo=user_repo,
        refresh_token=data.refresh_token
    )
    if not status:
        raise HTTPException(status_code=400, detail="Logout failed")
    return {
        "status": True,
        "message": "Logout successful"
    }


@router.get("/check_token")
async def check_token(
        current_user: Annotated[UserTokenData, Depends(get_user_info_by_token)]
):
    """Проверка валидности токена и получение информации о пользователе"""
    return {
        "status": True,
        "message": "Token is valid",
        "user": current_user,
    }


@router.post("/refresh_token", response_model=LoginUserResponse)
async def refresh_tokens(
        data: UserLogout,
        user_repo: UserRepository = Depends(get_user_repo),
):
    """Обновление access токена с помощью refresh токена"""
    res = await AuthService.refresh_tokens(
        refresh_token=data.refresh_token,
        user_repo=user_repo
    )
    if not res:
        raise HTTPException(status_code=401, detail="Invalid refresh token")

    return {
        "status": True,
        "message": "Tokens refreshed successfully",
        "access_token": res["access_token"],
        "refresh_token": res["refresh_token"],
        "token_type": "bearer",
        "user_id": res["user_id"],
    }
