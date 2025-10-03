from typing import Optional

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, model_validator

from cruds.exp import CrudAlreadyExists, CrudNotFound
from cruds.users import (
    add_user,
    delete_user_by_id,
    get_all_users,
    get_user_by_id,
    update_user_by_id,
)
from dependencies import DBSessionDep, OAuth2Token
from models import User
from settings.config import settings

router = APIRouter(prefix="/users", tags=["users"])


class UserUpdate(BaseModel):
    username: Optional[str] = None
    email: Optional[str] = None
    password: Optional[str] = None

    # At least one field must be provided
    @model_validator(mode="after")
    def check_at_least_one_field(self):
        if not self.username and not self.email and not self.password:
            raise ValueError("At least one field must be provided")
        return self


class UserCreate(BaseModel):
    username: str
    email: str
    password: str


class UserBody(BaseModel):
    username: str
    email: str
    id: int


class UserRequestResponse(BaseModel):
    message: str
    user_id: int


@router.post("/", response_model=UserRequestResponse)
async def create_user(
    user: UserCreate,
    db_session: DBSessionDep,
    token: OAuth2Token,
) -> UserRequestResponse:
    try:
        if len(user.password) < settings.PASSWORD_LENGTH_MIN:
            raise HTTPException(
                status_code=400,
                detail=f"Password must be at least {settings.PASSWORD_LENGTH_MIN} characters long",
            )
        if len(user.password) > settings.PASSWORD_LENGTH_MAX:
            raise HTTPException(
                status_code=400,
                detail=f"Password must be less than {settings.PASSWORD_LENGTH_MAX} characters long",
            )

        user = await add_user(db_session, user.username, user.email, user.password)
        return UserRequestResponse(message="User created", user_id=user.id)
    except CrudAlreadyExists:
        raise HTTPException(
            status_code=400,
            detail="User already exists with that username or email",
        )
    except HTTPException as e:
        raise e
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/{user_id}", response_model=UserBody)
async def get_user(
    user_id: int,
    db_session: DBSessionDep,
    token: OAuth2Token,
) -> UserBody:
    try:
        user = await get_user_by_id(db_session, user_id)
        return UserBody.model_validate(user.model_dump())
    except CrudNotFound:
        raise HTTPException(status_code=404, detail="User not found")
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.delete("/{user_id}", response_model=UserRequestResponse)
async def delete_user(
    user_id: int,
    db_session: DBSessionDep,
    token: OAuth2Token,
) -> UserRequestResponse:
    try:
        await delete_user_by_id(db_session, user_id)
        return UserRequestResponse(message=f"User {user_id} deleted", user_id=user_id)
    except CrudNotFound:
        raise HTTPException(status_code=404, detail=f"User with id {user_id} not found")
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.put("/{user_id}", response_model=UserRequestResponse)
async def put_user(
    user_id: int,
    user: UserUpdate,
    db_session: DBSessionDep,
    token: OAuth2Token,
) -> UserRequestResponse:
    try:
        user = await update_user_by_id(
            db_session, user_id, user.username, user.email, user.password
        )
        return UserRequestResponse(message=f"User {user_id} updated", user_id=user.id)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/", response_model=list[UserBody])
async def list_all_users(
    db_session: DBSessionDep,
    token: OAuth2Token,
) -> list[User]:
    return [UserBody(**u.model_dump()) for u in await get_all_users(db_session)]
