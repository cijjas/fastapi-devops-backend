import time
from datetime import datetime, timedelta, timezone
from unittest.mock import patch

import pytest
from fastapi import status
from jose import jwt

from dependencies import get_current_user, TokenType
from routers.auth import create_token
from settings.config import settings


def test_u_auth_create_access_token():
    # Given
    data = {"sub": "testuser"}
    ts = datetime.now(timezone.utc)
    # When
    token = create_token(data, token_type=TokenType.ACCESS)
    # Then
    # Verify token can be decoded
    decoded = jwt.decode(token, settings.SECRET_KEY, algorithms=[settings.ALGORITHM])
    assert decoded["sub"] == "testuser"
    assert "exp" in decoded
    exp_datetime = datetime.fromtimestamp(decoded["exp"], timezone.utc)
    assert exp_datetime > ts


def test_u_auth_create_access_token_with_expiration():
    # Given
    EXPIRE_DELTA = 60 * 60
    data = {"sub": "testuser"}
    expires_delta = timedelta(minutes=EXPIRE_DELTA)
    ts = int(time.time())
    # When
    token = create_token(data, expires_delta, token_type=TokenType.ACCESS)
    # Then
    decoded = jwt.decode(token, settings.SECRET_KEY, algorithms=[settings.ALGORITHM])
    assert decoded["sub"] == "testuser"
    assert "exp" in decoded
    exp_datetime = decoded["exp"]
    assert exp_datetime >= ts + EXPIRE_DELTA * 60  # Expire delta is in minutes


@pytest.mark.asyncio
async def test_u_get_current_user_invalid_token(db_session):
    # Given
    from fastapi import HTTPException

    # Create an invalid token
    token = "invalid_token"
    # When
    with pytest.raises(HTTPException) as exc_info:
        await get_current_user(token, db_session)
    # Then
    assert exc_info.value.status_code == status.HTTP_401_UNAUTHORIZED
    assert exc_info.value.detail == "Invalid token"


@pytest.mark.asyncio
async def test_u_get_current_user_expired_token(db_session):
    # Given
    data = {"sub": "testuser"}
    expires_delta = timedelta(minutes=-1)  # Expired token
    # When
    token = create_token(data, expires_delta, token_type=TokenType.ACCESS)

    with pytest.raises(Exception) as exc_info:
        await get_current_user(token, db_session)
    assert exc_info.value.status_code == status.HTTP_401_UNAUTHORIZED
    assert exc_info.value.detail == "Invalid token"


def test_u_auth_token_types_have_different_expiration():
    # Given
    data = {"sub": "testuser"}
    ts = int(time.time())

    # When
    access_token = create_token(data, token_type=TokenType.ACCESS)
    refresh_token = create_token(data, token_type=TokenType.REFRESH)

    # Then
    access_decoded = jwt.decode(
        access_token, settings.SECRET_KEY, algorithms=[settings.ALGORITHM]
    )
    refresh_decoded = jwt.decode(
        refresh_token, settings.SECRET_KEY, algorithms=[settings.ALGORITHM]
    )

    # Verify that refresh token expires later than access token
    assert refresh_decoded["exp"] > access_decoded["exp"]

    # Verify that the expiration times match the configured values
    access_exp_minutes = (access_decoded["exp"] - ts) / 60
    refresh_exp_minutes = (refresh_decoded["exp"] - ts) / 60

    assert (
        abs(access_exp_minutes - settings.ACCESS_TOKEN_EXPIRE_MINUTES) < 1
    )  # Allow 1 minute tolerance
    assert (
        abs(refresh_exp_minutes - settings.REFRESH_TOKEN_EXPIRE_MINUTES) < 1
    )  # Allow 1 minute tolerance

    # Verify iat claim is present and reasonable
    assert "iat" in access_decoded
    assert "iat" in refresh_decoded

    # Verify iat is close to current time (within 1 minute)
    assert abs(access_decoded["iat"] - ts) < 60
    assert abs(refresh_decoded["iat"] - ts) < 60

    # Verify iat is before exp
    assert access_decoded["iat"] < access_decoded["exp"]
    assert refresh_decoded["iat"] < refresh_decoded["exp"]
