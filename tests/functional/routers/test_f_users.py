import pytest
from fastapi import HTTPException
from httpx import AsyncClient
from sqlmodel.ext.asyncio.session import AsyncSession

from cruds.exp import CrudNotFound
from settings.config import Settings


@pytest.mark.asyncio
async def test_f_users_post(
    test_client: AsyncClient,
    db_session: AsyncSession,
    valid_auth_token: str,
):
    # Given
    from cruds.users import delete_user_by_id, get_user_by_id

    TEST_USERNAME = "michael"
    TEST_EMAIL = "michael@itba.edu.ar"
    TEST_PASSWORD = "password123"

    # When
    resp = await test_client.post(
        "/users/",
        json={
            "username": TEST_USERNAME,
            "email": TEST_EMAIL,
            "password": TEST_PASSWORD,
        },
        headers={"Authorization": f"Bearer {valid_auth_token}"},
    )

    # Then
    assert resp.status_code == 200, f"Status code is not 200: {resp.text}"
    data = resp.json()
    assert "created" in data["message"]
    assert data["user_id"] is not None

    user_id = data["user_id"]

    # When
    user = await get_user_by_id(db_session, user_id)

    # Then
    assert user.username == TEST_USERNAME
    assert user.email == TEST_EMAIL
    assert user.verify_password(TEST_PASSWORD)
    # Cleanup
    await delete_user_by_id(
        db_session,
        user_id,
    )


@pytest.mark.asyncio
async def test_f_users_get(
    test_client: AsyncClient,
    db_session: AsyncSession,
    valid_auth_token: str,
):
    try:
        # Given
        from cruds.users import add_user, delete_user_by_id

        TEST_USERNAME = "michael_get_test"
        TEST_EMAIL = "michael@itba.edu.ar"
        TEST_PASSWORD = "password123"

        test_user = None
        test_user = await add_user(
            db_session, username=TEST_USERNAME, email=TEST_EMAIL, password=TEST_PASSWORD
        )

        # When
        resp = await test_client.get(
            f"/users/{test_user.id}",
            headers={"Authorization": f"Bearer {valid_auth_token}"},
        )

        # Then
        data = resp.json()
        assert resp.status_code == 200, f"Status code is not 200: {data}"
        assert data["username"] == TEST_USERNAME
        assert data["id"] == test_user.id
        assert data["email"] == TEST_EMAIL
        assert "password" not in data
    finally:
        # Cleanup
        try:
            if test_user:
                await delete_user_by_id(db_session, test_user.id)
        except CrudNotFound:
            pass


@pytest.mark.asyncio
async def test_f_users_delete(
    test_client: AsyncClient,
    db_session: AsyncSession,
    valid_auth_token: str,
):
    try:
        # Given
        from routers.users import (
            UserCreate,
            UserRequestResponse,
            add_user,
            delete_user_by_id,
            get_user_by_id,
        )

        TEST_USERNAME = "michael_delete_test"
        TEST_EMAIL = "michael@itba.edu.ar"
        TEST_PASSWORD = "password123"

        test_user = None
        test_user = await add_user(
            db_session, username=TEST_USERNAME, email=TEST_EMAIL, password=TEST_PASSWORD
        )
        user_id = test_user.id

        # When
        resp = await test_client.delete(
            f"/users/{user_id}",
            headers={"Authorization": f"Bearer {valid_auth_token}"},
        )

        # Then
        data = resp.json()
        assert resp.status_code == 200, f"Status code is not 200: {data}"
        assert data["message"] == f"User {user_id} deleted"
        assert data["user_id"] == user_id

        with pytest.raises(CrudNotFound):
            await get_user_by_id(db_session, user_id)
        test_user = None

    finally:
        # Cleanup
        try:
            if test_user:
                await delete_user_by_id(db_session, test_user.id)
        except CrudNotFound:
            pass


@pytest.mark.asyncio
async def test_f_users_put(
    test_client: AsyncClient,
    db_session: AsyncSession,
    valid_auth_token: str,
):
    try:
        # Given
        from cruds.users import add_user, delete_user_by_id, get_user_by_id

        TEST_USERNAME = "michael_put_test"
        TEST_EMAIL = "michael@itba.edu.ar"
        TEST_PASSWORD = "password123"
        NEW_USERNAME = "michael_updated"
        NEW_EMAIL = "michael_updated@itba.edu.ar"
        NEW_PASSWORD = "password456"
        test_user = None
        test_user = await add_user(
            db_session, username=TEST_USERNAME, email=TEST_EMAIL, password=TEST_PASSWORD
        )
        user_id = test_user.id

        # When
        resp = await test_client.put(
            f"/users/{user_id}",
            json={
                "username": NEW_USERNAME,
                "email": NEW_EMAIL,
                "password": NEW_PASSWORD,
            },
            headers={"Authorization": f"Bearer {valid_auth_token}"},
        )

        # Then
        data = resp.json()
        assert resp.status_code == 200, f"Status code is not 200: {data}"
        assert data["user_id"] == user_id
        assert data["message"] == f"User {user_id} updated"
        # Verify the update persisted
        updated_user = await get_user_by_id(db_session, user_id)
        assert updated_user.username == NEW_USERNAME
        assert updated_user.email == NEW_EMAIL
        assert updated_user.verify_password(NEW_PASSWORD)
    finally:
        # Cleanup
        try:
            if test_user:
                await delete_user_by_id(db_session, test_user.id)
        except CrudNotFound:
            pass


@pytest.mark.asyncio
async def test_f_users_put_without_password(
    test_client: AsyncClient,
    db_session: AsyncSession,
    valid_auth_token: str,
):
    try:
        # Given
        from cruds.users import add_user, delete_user_by_id, get_user_by_id

        TEST_USERNAME = "michael_put_test"
        TEST_EMAIL = "michael@itba.edu.ar"
        TEST_PASSWORD = "password123"
        NEW_USERNAME = "michael_updated"
        NEW_EMAIL = "michael_updated@itba.edu.ar"
        test_user = None
        test_user = await add_user(
            db_session, username=TEST_USERNAME, email=TEST_EMAIL, password=TEST_PASSWORD
        )
        user_id = test_user.id

        # When
        resp = await test_client.put(
            f"/users/{user_id}",
            json={
                "username": NEW_USERNAME,
                "email": NEW_EMAIL,
            },
            headers={"Authorization": f"Bearer {valid_auth_token}"},
        )

        # Then
        data = resp.json()
        assert resp.status_code == 200, f"Status code is not 200: {data}"
        assert data["user_id"] == user_id
        assert data["message"] == f"User {user_id} updated"
        # Verify the update persisted
        updated_user = await get_user_by_id(db_session, user_id)
        assert updated_user.username == NEW_USERNAME
        assert updated_user.email == NEW_EMAIL
        assert updated_user.verify_password(TEST_PASSWORD)
    finally:
        # Cleanup
        try:
            if test_user:
                await delete_user_by_id(db_session, test_user.id)
        except CrudNotFound:
            pass


@pytest.mark.asyncio
@pytest.mark.parametrize(
    "test_users",
    [
        [],  # No users
        [("user1", "user1@example.com", "password1")],  # One user
        [  # Three users
            ("user1", "user1@example.com", "password1"),
            ("user2", "user2@example.com", "password2"),
            ("user3", "user3@example.com", "password3"),
        ],
    ],
)
async def test_f_users_get_all(
    test_client: AsyncClient,
    db_session: AsyncSession,
    test_users: list[tuple[str, str]],
    valid_auth_token: str,
):
    created_users = []
    try:
        # Given
        from cruds.users import add_user, delete_user_by_id

        # Create test users
        for username, email, password in test_users:
            user = await add_user(db_session, username, email, password)
            created_users.append(user)

        # When
        resp = await test_client.get(
            "/users/", headers={"Authorization": f"Bearer {valid_auth_token}"}
        )

        # Then
        data = resp.json()
        assert resp.status_code == 200, f"Status code is not 200: {data}"

        # Verify all created users are in the response
        for created_user in created_users:
            assert any(
                u["id"] == created_user.id
                and u["username"] == created_user.username
                and u["email"] == created_user.email
                for u in data
            )

        # Verify the count matches (there might be other users in the database)
        assert len(data) >= len(test_users)

        # Verify the users do not include password
        for u in data:
            assert "password" not in u

    finally:
        # Cleanup
        for user in created_users:
            try:
                await delete_user_by_id(db_session, user.id)
            except CrudNotFound:
                pass  # User already deleted


@pytest.mark.asyncio
async def test_f_users_post_password_length_too_short(
    test_client: AsyncClient,
    valid_auth_token: str,
):
    # Given

    TEST_USERNAME = "michael"
    TEST_EMAIL = "michael@itba.edu.ar"

    # When
    resp = await test_client.post(
        "/users/",
        json={
            "username": TEST_USERNAME,
            "email": TEST_EMAIL,
            "password": "",
        },
        headers={"Authorization": f"Bearer {valid_auth_token}"},
    )

    # Then
    assert resp.status_code == 400, f"Status code is not 200: {resp.text}"


@pytest.mark.asyncio
async def test_f_users_post_password_length_too_long(
    test_client: AsyncClient, test_settings: Settings, valid_auth_token: str
):
    # Given

    TEST_USERNAME = "michael"
    TEST_EMAIL = "michael@itba.edu.ar"

    # When
    resp = await test_client.post(
        "/users/",
        json={
            "username": TEST_USERNAME,
            "email": TEST_EMAIL,
            "password": "*" * (test_settings.PASSWORD_LENGTH_MAX + 1),
        },
        headers={"Authorization": f"Bearer {valid_auth_token}"},
    )

    # Then
    assert resp.status_code == 400


@pytest.mark.asyncio
async def test_f_users_post_duplicate_username_email(
    test_client: AsyncClient,
    db_session: AsyncSession,
    valid_auth_token: str,
):
    try:
        # Given
        from cruds.users import add_user, delete_user_by_id

        TEST_USERNAME = "fede_duplicate_test"
        TEST_EMAIL = "fede_duplicate@itba.edu.ar"
        TEST_PASSWORD = "password123"

        # Create initial user
        test_user = await add_user(
            db_session, username=TEST_USERNAME, email=TEST_EMAIL, password=TEST_PASSWORD
        )

        # When - Try to create user with same username
        resp_username = await test_client.post(
            "/users/",
            json={
                "username": TEST_USERNAME,
                "email": "different@itba.edu.ar",
                "password": TEST_PASSWORD,
            },
            headers={"Authorization": f"Bearer {valid_auth_token}"},
        )

        # Then - Verify username duplicate error
        assert resp_username.status_code == 400
        data_username = resp_username.json()
        assert (
            "User already exists with that username or email" in data_username["detail"]
        )

        # When - Try to create user with same email
        resp_email = await test_client.post(
            "/users/",
            json={
                "username": "different_username",
                "email": TEST_EMAIL,
                "password": TEST_PASSWORD,
            },
            headers={"Authorization": f"Bearer {valid_auth_token}"},
        )

        # Then - Verify email duplicate error
        assert resp_email.status_code == 400
        data_email = resp_email.json()
        assert "User already exists with that username or email" in data_email["detail"]

    finally:
        # Cleanup
        try:
            if test_user:
                await delete_user_by_id(db_session, test_user.id)
        except CrudNotFound:
            pass
