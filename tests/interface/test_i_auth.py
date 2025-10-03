import pytest
from fastapi import status


@pytest.mark.asyncio
async def test_i_login_for_access_token_success(
    test_client, valid_auth_username, valid_auth_password, valid_auth_email
):
    # Given
    # When
    response = await test_client.post(
        "/auth/login",
        data={"username": valid_auth_username, "password": valid_auth_password},
    )
    # Then
    assert response.status_code == status.HTTP_200_OK
    data = response.json()
    assert "access_token" in data
    assert "refresh_token" in data
    assert data["token_type"] == "bearer"

    # When
    response = await test_client.post(
        "/auth/me",
        headers={"Authorization": f"Bearer {data['access_token']}"},
    )
    # Then
    assert response.status_code == status.HTTP_200_OK
    data = response.json()
    assert data["username"] == valid_auth_username
    assert data["email"] == valid_auth_email
    assert "id" in data


@pytest.mark.asyncio
async def test_i_login_for_access_token_invalid_credentials(
    test_client, valid_auth_username, valid_auth_password
):
    # Given
    # A valid user and the wrong password
    # When
    response = await test_client.post(
        "/auth/login",
        data={"username": valid_auth_username, "password": valid_auth_password + "1"},
    )
    assert response.status_code == status.HTTP_401_UNAUTHORIZED


@pytest.mark.asyncio
async def test_i_login_for_access_token_invalid_credentials_username(
    test_client, valid_auth_username, valid_auth_password
):
    # Given
    # A valid user and the wrong password
    # When
    response = await test_client.post(
        "/auth/login",
        data={"username": valid_auth_username + "1", "password": valid_auth_password},
    )
    assert response.status_code == status.HTTP_401_UNAUTHORIZED


@pytest.mark.asyncio
async def test_i_login_for_access_token_admin_user(
    test_client, admin_username, admin_password
):
    # Given
    # When
    response = await test_client.post(
        "/auth/login",
        data={"username": admin_username, "password": admin_password},
    )
    # Then
    assert response.status_code == status.HTTP_200_OK
    data = response.json()
    assert "access_token" in data
    assert data["token_type"] == "bearer"


@pytest.mark.asyncio
async def test_i_token_refresh_success(
    test_client, valid_auth_username, valid_auth_password, valid_auth_email
):
    # Given
    response = await test_client.post(
        "/auth/login",
        data={"username": valid_auth_username, "password": valid_auth_password},
    )
    assert response.status_code == status.HTTP_200_OK
    data = response.json()
    assert "access_token" in data
    assert "refresh_token" in data

    token = data["refresh_token"]

    # When
    response = await test_client.post(
        "/auth/refresh",
        headers={"Authorization": f"Bearer {token}"},
    )
    # Then
    assert response.status_code == status.HTTP_200_OK
    data = response.json()
    assert "access_token" in data
    assert data["token_type"] == "bearer"

    # validate new token
    response = await test_client.post(
        "/auth/me",
        headers={"Authorization": f"Bearer {data['access_token']}"},
    )
    # Then
    assert response.status_code == status.HTTP_200_OK
    data = response.json()
    assert data["username"] == valid_auth_username
    assert data["email"] == valid_auth_email


@pytest.mark.asyncio
async def test_i_token_refresh_with_invalid_token_fail(
    test_client, valid_auth_username, valid_auth_password, valid_auth_email
):
    # Given
    response = await test_client.post(
        "/auth/login",
        data={"username": valid_auth_username, "password": valid_auth_password},
    )
    assert response.status_code == status.HTTP_200_OK
    data = response.json()
    assert "access_token" in data

    token = data["access_token"]

    # When
    response = await test_client.post(
        "/auth/refresh",
        headers={"Authorization": f"Bearer {token}"},
    )
    # Then
    assert response.status_code == status.HTTP_401_UNAUTHORIZED
