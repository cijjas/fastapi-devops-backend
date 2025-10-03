import uuid
import pytest
from sqlmodel.ext.asyncio.session import AsyncSession

from cruds.exp import CrudNotFound, CrudAlreadyExists
from cruds.users import (
    add_user,
    delete_user_by_id,
    get_all_users,
    get_user_by_id,
    update_user_by_id,
)


@pytest.mark.asyncio
async def test_f_get_user_by_id_not_found(db_session: AsyncSession):
    # Given
    non_existent_id = 9999999

    # When/Then
    with pytest.raises(CrudNotFound) as exc_info:
        await get_user_by_id(db_session, non_existent_id)
    assert exc_info.value.status_code == 404
    assert exc_info.match("User with id 9999999 not found")


@pytest.mark.asyncio
async def test_f_delete_user_by_id_not_found(db_session: AsyncSession):
    # Given
    non_existent_id = 9999999

    # When/Then
    with pytest.raises(CrudNotFound) as exc_info:
        await delete_user_by_id(db_session, non_existent_id)
    assert exc_info.value.status_code == 404
    assert exc_info.match("User with id 9999999 not found")


@pytest.mark.asyncio
async def test_f_add_user(db_session: AsyncSession):
    try:
        # Given
        username = "testuser"
        email = "test@example.com"
        password = "testpassword"

        # When
        user = await add_user(db_session, username, email, password)

        # Then
        assert user.username == username
        assert user.email == email
        assert user.verify_password(password)
        assert user.id is not None
    finally:
        # Cleanup
        try:
            await delete_user_by_id(db_session, user.id)
        except CrudNotFound:
            pass  # User already deleted


@pytest.mark.asyncio
async def test_f_get_user_by_id(db_session: AsyncSession):
    # Given
    username = "testuser"
    email = "test@example.com"
    password = "testpassword"
    created_user = await add_user(db_session, username, email, password)

    try:
        # When
        retrieved_user = await get_user_by_id(db_session, created_user.id)

        # Then
        assert retrieved_user.id == created_user.id
        assert retrieved_user.username == username
        assert retrieved_user.email == email
        assert retrieved_user.verify_password(password)
    finally:
        # Cleanup
        await delete_user_by_id(db_session, created_user.id)


@pytest.mark.asyncio
async def test_f_delete_user_by_id(db_session: AsyncSession):
    # Given
    username = "testuser"
    email = "test@example.com"
    password = "testpassword"
    created_user = await add_user(db_session, username, email, password)

    try:
        # When
        await delete_user_by_id(db_session, created_user.id)

        # Then
        with pytest.raises(CrudNotFound) as exc_info:
            await get_user_by_id(db_session, created_user.id)
        assert exc_info.value.status_code == 404
        assert exc_info.match(f"User with id {created_user.id} not found")
    finally:
        # Cleanup - in case the test fails before deletion
        try:
            await delete_user_by_id(db_session, created_user.id)
        except CrudNotFound:
            pass  # User already deleted


@pytest.mark.asyncio
async def test_f_get_all_users(db_session: AsyncSession):
    # Given
    users = [
        ("user1", "user1@example.com", "password1"),
        ("user2", "user2@example.com", "password2"),
        ("user3", "user3@example.com", "password3"),
    ]
    created_users = []

    try:
        # Create test users
        for username, email, password in users:
            user = await add_user(db_session, username, email, password)
            created_users.append(user)

        # When
        all_users = await get_all_users(db_session)

        # Then
        assert len(all_users) >= len(
            users
        )  # There might be other users in the database
        for created_user in created_users:
            assert any(
                u.id == created_user.id
                and u.username == created_user.username
                and u.email == created_user.email
                and u.password == created_user.password
                for u in all_users
            )
    finally:
        # Cleanup
        for user in created_users:
            try:
                await delete_user_by_id(db_session, user.id)
            except CrudNotFound:
                pass  # User already deleted


@pytest.mark.asyncio
async def test_f_update_user(db_session: AsyncSession):
    # Given
    original_username = "originaluser"
    original_email = "original@example.com"
    original_password = "originalpassword"
    new_username = "updateduser"
    new_email = "updated@example.com"
    new_password = "updatedpassword"

    created_user = await add_user(
        db_session, original_username, original_email, original_password
    )

    try:
        # When
        updated_user = await update_user_by_id(
            db_session, created_user.id, new_username, new_email, new_password
        )

        # Then
        assert updated_user.id == created_user.id
        assert updated_user.username == new_username
        assert updated_user.email == new_email
        assert updated_user.verify_password(new_password)

        # Verify the update persisted
        retrieved_user = await get_user_by_id(db_session, created_user.id)
        assert retrieved_user.username == new_username
        assert retrieved_user.email == new_email
        assert retrieved_user.verify_password(new_password)
    finally:
        # Cleanup
        try:
            await delete_user_by_id(db_session, created_user.id)
        except CrudNotFound:
            pass  # User already deleted


@pytest.mark.asyncio
async def test_f_update_user_not_found(db_session: AsyncSession):
    # Given
    non_existent_id = 9999999

    # When/Then
    with pytest.raises(CrudNotFound) as exc_info:
        await update_user_by_id(db_session, non_existent_id, "some", "some", "some")
    assert exc_info.match(f"User with id {non_existent_id} not found")


@pytest.mark.asyncio
async def test_f_add_user_duplicate_username(db_session: AsyncSession):
    # Given
    username = uuid.uuid4().hex
    email1 = "test1@example.com"
    email2 = "test2@example.com"
    password = "testpassword"

    # Create first user
    user1 = await add_user(db_session, username, email1, password)

    try:
        # When/Then - Try to create second user with same username
        with pytest.raises(CrudAlreadyExists) as exc_info:
            await add_user(db_session, username, email2, password)
        assert exc_info.value.status_code == 400
        assert exc_info.match(f"User with username {username} already exists")
    finally:
        # Cleanup
        try:
            await delete_user_by_id(db_session, user1.id)
        except CrudNotFound:
            pass  # User already deleted


@pytest.mark.asyncio
async def test_f_add_user_duplicate_email(db_session: AsyncSession):
    # Given
    username1 = "testuser1"
    username2 = "testuser2"
    email = f"{uuid.uuid4().hex}@example.com"
    password = "testpassword"

    # Create first user
    user1 = await add_user(db_session, username1, email, password)

    try:
        # When/Then - Try to create second user with same email
        with pytest.raises(CrudAlreadyExists) as exc_info:
            await add_user(db_session, username2, email, password)
        assert exc_info.value.status_code == 400
        assert exc_info.match(f"User with email {email} already exists")
    finally:
        # Cleanup
        try:
            await delete_user_by_id(db_session, user1.id)
        except CrudNotFound:
            pass  # User already deleted
