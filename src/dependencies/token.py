from enum import Enum
from typing import Annotated

from fastapi import Depends
from fastapi.security import OAuth2PasswordBearer

from typing import Optional

from fastapi import APIRouter, Depends, HTTPException, status
from jose import JWTError, jwt
from pydantic import BaseModel

from cruds.exp import CrudNotFound
from cruds.users import get_user_by_username
from dependencies import DBSessionDep
from models import User
from settings.config import settings


oauth2_scheme = OAuth2PasswordBearer(tokenUrl="login")

OAuth2Token = Annotated[str, Depends(oauth2_scheme)]


class TokenData(BaseModel):
    username: Optional[str] = None


class TokenType(str, Enum):
    ACCESS = "access"
    REFRESH = "refresh"


async def get_current_user(
    token: OAuth2Token,
    db_session: DBSessionDep,
) -> User:
    try:
        payload = jwt.decode(
            token, settings.SECRET_KEY, algorithms=[settings.ALGORITHM]
        )
        username: Optional[str] = payload.get("sub")
        token_type: Optional[str] = payload.get("token_type")
        if username is None or token_type is None:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid token"
            )
        if token_type != TokenType.ACCESS:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid token"
            )

    except JWTError:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid token"
        )

    try:
        user = await get_user_by_username(db_session, username)
    except CrudNotFound:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid token"
        )

    return user


AuthUser = Annotated[User, Depends(get_current_user)]
