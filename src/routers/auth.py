from datetime import datetime, timedelta, timezone
import logging
from typing import Annotated, Optional

from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordRequestForm
from jose import jwt
from pydantic import BaseModel

from cruds.exp import CrudNotFound
from cruds.users import get_user_by_username
from dependencies import DBSessionDep, OAuth2Token, AuthUser, TokenType
from settings.config import settings
from routers.users import UserBody

router = APIRouter(prefix="/auth", tags=["auth"])


class TokenResponse(BaseModel):
    access_token: str
    refresh_token: Optional[str] = None
    token_type: str


class HTTPUnauthorized(HTTPException):
    def __init__(
        self,
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Incorrect username or password",
        headers={"WWW-Authenticate": "Bearer"},
    ):
        super().__init__(status_code, detail, headers)


def create_token(
    data: dict,
    expires_delta: Optional[timedelta] = None,
    token_type: TokenType = TokenType.ACCESS,
):
    to_encode = data.copy()
    if expires_delta:
        expire = datetime.now(timezone.utc) + expires_delta
    else:
        expire = datetime.now(timezone.utc) + timedelta(
            minutes=(
                settings.ACCESS_TOKEN_EXPIRE_MINUTES
                if token_type == TokenType.ACCESS
                else settings.REFRESH_TOKEN_EXPIRE_MINUTES
            )
        )
    to_encode.update(
        {"exp": expire, "iat": datetime.now(timezone.utc), "token_type": token_type},
    )
    encoded_jwt = jwt.encode(
        to_encode, settings.SECRET_KEY, algorithm=settings.ALGORITHM
    )
    return encoded_jwt


@router.post("/login", response_model=TokenResponse)
async def login_for_access_token(
    db_session: DBSessionDep,
    form_data: Annotated[OAuth2PasswordRequestForm, Depends()],
):
    try:
        user = await get_user_by_username(db_session, form_data.username)
    except CrudNotFound:
        raise HTTPUnauthorized()

    if not user.verify_password(form_data.password):
        raise HTTPUnauthorized()

    access_token_expires = timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)
    access_token = create_token(
        data={"sub": user.username},
        expires_delta=access_token_expires,
        token_type=TokenType.ACCESS,
    )
    refresh_token_expires = timedelta(minutes=settings.REFRESH_TOKEN_EXPIRE_MINUTES)
    refresh_token = create_token(
        data={"sub": user.username},
        expires_delta=refresh_token_expires,
        token_type=TokenType.REFRESH,
    )
    return {
        "access_token": access_token,
        "refresh_token": refresh_token,
        "token_type": "bearer",
    }


@router.post("/refresh", response_model=TokenResponse)
async def refresh_token(
    token: OAuth2Token,
):
    payload = jwt.decode(token, settings.SECRET_KEY, algorithms=[settings.ALGORITHM])
    username: Optional[str] = payload.get("sub")
    token_type: Optional[str] = payload.get("token_type")
    if username is None or token_type is None:
        raise HTTPUnauthorized()
    if token_type != TokenType.REFRESH:
        raise HTTPUnauthorized()

    access_token_expires = timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)
    access_token = create_token(
        data={"sub": username},
        expires_delta=access_token_expires,
        token_type=TokenType.ACCESS,
    )
    return {
        "access_token": access_token,
        "refresh_token": token,
        "token_type": "bearer",
    }


@router.post("/me", response_model=UserBody)
async def get_token_user(
    user: AuthUser,
):
    return UserBody.model_validate(user.model_dump())
