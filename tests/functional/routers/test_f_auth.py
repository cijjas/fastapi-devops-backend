import pytest
from fastapi import HTTPException, status

from dependencies import get_current_user, TokenType
from routers.auth import create_token


@pytest.mark.asyncio
async def test_f_get_current_user_nonexistent_user(db_session):
    # Given
    # Token for a non-existent user in the DB
    token = create_token({"sub": "nonexistentuser"}, token_type=TokenType.ACCESS)
    # When
    with pytest.raises(HTTPException) as exc_info:
        await get_current_user(token, db_session)
    # Then
    assert exc_info.value.status_code == status.HTTP_401_UNAUTHORIZED
    assert exc_info.value.detail == "Invalid token"


@pytest.mark.asyncio
async def test_get_current_user_valid_token(valid_auth_username, db_session):
    # Create a valid token
    token = create_token({"sub": valid_auth_username}, token_type=TokenType.ACCESS)

    # Get user from token
    user = await get_current_user(token=token, db_session=db_session)
    assert user.username == valid_auth_username


@pytest.mark.asyncio
async def test_get_current_user_invalid_refresh_token(valid_auth_username, db_session):
    # Create a valid token
    token = create_token({"sub": valid_auth_username}, token_type=TokenType.REFRESH)

    # Get user from token
    with pytest.raises(HTTPException) as exc_info:
        await get_current_user(token=token, db_session=db_session)
    # Then
    assert exc_info.value.status_code == status.HTTP_401_UNAUTHORIZED
    assert exc_info.value.detail == "Invalid token"
