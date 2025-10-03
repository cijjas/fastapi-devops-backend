from contextlib import ExitStack
from datetime import timedelta
from typing import Generator
from uuid import uuid4

import pytest
import pytest_asyncio
from dotenv import load_dotenv
from httpx import ASGITransport, AsyncClient
from sqlmodel import SQLModel

from cruds.users import add_user, delete_user_by_id
from database import get_db_session, sessionmanager
from dependencies.token import TokenType
from main import app as actual_app
from routers.auth import create_token
from settings.config import Settings, settings

load_dotenv()


@pytest.fixture(scope="session")
def base_url() -> str:
    return f"http://{settings.HOST}:{settings.PORT}"


@pytest.fixture(scope="session")
def test_settings() -> Generator[Settings, None, None]:
    yield settings


@pytest.fixture(autouse=True)
def app():
    with ExitStack():
        yield actual_app


# Global flag to track if schema has been created
_schema_created = False

@pytest_asyncio.fixture(scope="function", autouse=True)
async def setup_test_database():
    """Create database schema once, then reuse for all tests."""
    global _schema_created
    import models  # noqa: F401 - Import models to register them with SQLModel
    
    if not _schema_created:
        # Create all tables only once
        async with sessionmanager._engine.begin() as conn:
            await conn.run_sync(SQLModel.metadata.create_all)
        
        # Create admin user for interface tests
        from cruds.users import add_admin_user
        async with sessionmanager.session() as db_session:
            await add_admin_user(db_session)
        
        _schema_created = True
    
    yield


@pytest_asyncio.fixture
async def test_client(app, base_url: str):
    async with AsyncClient(
        transport=ASGITransport(app=app), base_url=base_url, follow_redirects=True
    ) as client:
        yield client


@pytest_asyncio.fixture(scope="function", loop_scope="function")
async def db_session():
    async with sessionmanager.session() as session:
        try:
            await session.begin()
            yield session
        finally:
            await session.rollback()
    await sessionmanager.dispose()


# This fixture is used to override the db_session dependency for the tests
# Is automatically used for all tests
@pytest.fixture(scope="function", autouse=True)
def db_session_override(app, db_session):
    async def get_db_session_override():
        yield db_session

    app.dependency_overrides[get_db_session] = get_db_session_override


@pytest.fixture
def valid_auth_password(db_session):

    yield str(uuid4())


@pytest.fixture
def valid_auth_email():
    yield f"{str(uuid4())}@example.com"


@pytest_asyncio.fixture
async def valid_auth_username(db_session, valid_auth_password, valid_auth_email):
    username = uuid4().hex
    user = await add_user(db_session, username, valid_auth_email, valid_auth_password)
    yield user.username
    await delete_user_by_id(db_session, user.id)


@pytest_asyncio.fixture
async def valid_auth_token(valid_auth_username):
    yield create_token(
        data={"sub": valid_auth_username},
        expires_delta=timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES),
        token_type=TokenType.ACCESS,
    )


@pytest.fixture
def admin_username(test_settings):
    yield test_settings.ADMIN_USERNAME


@pytest.fixture
def admin_password(test_settings):
    yield test_settings.ADMIN_PASSWORD


@pytest.fixture
def admin_email(test_settings):
    yield test_settings.ADMIN_EMAIL
