from datetime import timedelta, datetime, UTC
from typing import Annotated

import jwt
from fastapi import HTTPException, status, Depends, Request
from fastapi.security import OAuth2PasswordBearer

from app.core.config import (
    ACCESS_TOKEN_EXPIRE_MINUTES, SECRET_ACCESS_KEY, ALGORITHM_ACCESS_KEY,
    REFRESH_TOKEN_EXPIRE_MINUTES, SECRET_REFRESH_KEY, ALGORITHM_REFRESH_KEY,
    lprint,
)
from app.schemas import UserTokenData


oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/auth/login")


def get_token(request: Request):
    auth_headers: str | None = request.headers.get("Authorization")
    if not auth_headers or not auth_headers.startswith("Bearer "):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Token is required",
            headers={"WWW-Authenticate": "Bearer"},
        )
    token = auth_headers.split(" ")[1]
    if not token:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Token is required",
            headers={"WWW-Authenticate": "Bearer"},
        )
    return token


class CreateJWTToken:
    @classmethod
    def create_access_token(cls, data: UserTokenData) -> str:
        """Создание access JWT токена"""
        to_encode = data.model_dump()

        return cls.__create_jwt_token(data=to_encode, token_type="access")

    @classmethod
    def create_refresh_token(cls, user_id: str, jti: str) -> str:
        """Создание refresh JWT токена"""
        data = {
            "sub": user_id,
            "jti": jti,
        }
        return cls.__create_jwt_token(data=data, token_type="refresh")

    @staticmethod
    def __create_jwt_token(data: dict, token_type: str) -> str:
        """Создание JWT токена
        :param data: данные для токена
        :param token_type: тип токена (access или refresh)
        :return: JWT токен"""
        if token_type == "refresh":
            expire_minutes = REFRESH_TOKEN_EXPIRE_MINUTES
            secret_key = SECRET_REFRESH_KEY
            algorithm = ALGORITHM_REFRESH_KEY
        elif token_type == "access":
            expire_minutes = ACCESS_TOKEN_EXPIRE_MINUTES
            secret_key = SECRET_ACCESS_KEY
            algorithm = ALGORITHM_ACCESS_KEY
        else:
            raise ValueError("Invalid token type")

        time_now = datetime.now(UTC)
        data.update({"iat": time_now})
        expire = time_now + timedelta(minutes=expire_minutes)
        data.update({"exp": expire})
        lprint.debug(data)
        encoded_jwt = jwt.encode(data, secret_key, algorithm=algorithm)
        lprint.debug("JWT token created:", encoded_jwt)
        return encoded_jwt


def decode_refresh_jwt_token(token: str) -> dict:
    try:
        lprint.debug("Decoding JWT token:", token)
        payload = jwt.decode(token, SECRET_REFRESH_KEY, algorithms=[ALGORITHM_REFRESH_KEY])
        return payload
    except jwt.ExpiredSignatureError:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Refresh token has expired",
            headers={"WWW-Authenticate": "Bearer"},
        )
    except jwt.InvalidTokenError:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Could not validate refresh token",
            headers={"WWW-Authenticate": "Bearer"},
        )
    except Exception:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Could not validate refresh token",
            headers={"WWW-Authenticate": "Bearer"},
        )


# def decode_jwt_token(token: str = Depends(get_token)) -> dict:
def decode_jwt_token(token: str = Depends(oauth2_scheme)) -> dict:
    try:
        lprint.debug("Decoding JWT token:", token)
        payload = jwt.decode(token, SECRET_ACCESS_KEY, algorithms=[ALGORITHM_ACCESS_KEY])
        return payload
    except jwt.ExpiredSignatureError:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Token has expired",
            headers={"WWW-Authenticate": "Bearer"},
        )
    except jwt.InvalidTokenError:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Could not validate token",
            headers={"WWW-Authenticate": "Bearer"},
        )
    except Exception:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Could not validate token",
            headers={"WWW-Authenticate": "Bearer"},
        )


def get_user_info_by_token(payload: Annotated[dict, Depends(decode_jwt_token)]) -> UserTokenData:
    """Получение информации о пользователе из токена"""
    user_data = UserTokenData.model_validate(payload)
    if not user_data.is_active:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="User is inactive",
            headers={"WWW-Authenticate": "Bearer"},
        )
    return user_data
