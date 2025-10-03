from typing import Optional

from sqlmodel import delete, select
from sqlmodel.ext.asyncio.session import AsyncSession

from settings.config import settings
from cruds.exp import CrudNotFound, CrudAlreadyExists
from models import User


async def add_user(
    db_session: AsyncSession, username: str, email: str, password: str
) -> User:
    # Verify that the username is not already taken
    try:
        await get_user_by_username(db_session, username)
    except CrudNotFound:
        pass
    else:
        raise CrudAlreadyExists(f"User with username {username} already exists")

    # Verify that the email is not already taken
    try:
        await get_user_by_email(db_session, email)
    except CrudNotFound:
        pass
    else:
        raise CrudAlreadyExists(f"User with email {email} already exists")

    user_item = User(username=username, email=email, password=password)
    db_session.add(user_item)
    await db_session.commit()
    return user_item


async def get_user_by_id(db_session: AsyncSession, user_id: int) -> User:
    results = await db_session.exec(select(User).where(User.id == user_id))
    user = results.first()
    if not user:
        raise CrudNotFound(f"User with id {user_id} not found")
    return user


async def get_user_by_email(db_session: AsyncSession, email: str) -> User:
    results = await db_session.exec(select(User).where(User.email == email))
    user = results.first()
    if not user:
        raise CrudNotFound(f"User with email {email} not found")
    return user


async def get_user_by_username(db_session: AsyncSession, username: str) -> User:
    results = await db_session.exec(select(User).where(User.username == username))
    user = results.first()
    if not user:
        raise CrudNotFound(f"User with username {username} not found")
    return user


async def delete_user_by_id(db_session: AsyncSession, user_id: int) -> None:
    user = await get_user_by_id(db_session, user_id)
    await db_session.delete(user)
    await db_session.commit()


async def get_all_users(db_session: AsyncSession) -> list[User]:
    results = await db_session.exec(select(User))
    return results.all()


async def update_user_by_id(
    db_session: AsyncSession,
    user_id: int,
    username: Optional[str] = None,
    email: Optional[str] = None,
    password: Optional[str] = None,
) -> User:
    user = await get_user_by_id(
        db_session, user_id
    )  # Raise CrudNotFound if user does not exist
    if username:
        user.username = username
    if email:
        user.email = email
    if password:
        user.password = User._hash_password(password)
    db_session.add(user)
    await db_session.commit()
    return user


async def add_admin_user(db_session: AsyncSession) -> User:
    try:
        await add_user(
            db_session,
            settings.ADMIN_USERNAME,
            settings.ADMIN_EMAIL,
            settings.ADMIN_PASSWORD,
        )
        return
    except CrudAlreadyExists:
        pass
