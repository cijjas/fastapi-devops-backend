import pytest
from pydantic import ValidationError

from models import User
from settings.config import settings


def test_u_user_password_hashing():
    # Given
    password = "testpassword123"

    # When
    user1 = User(username="user1", email="user1@example.com", password=password)
    user2 = User(username="user2", email="user2@example.com", password=password)

    # Then
    assert user1.password != user2.password, (
        "Two users with the same password should have different hashes"
    )
    assert user1.verify_password(password), (
        "User1 should verify with the original password"
    )
    assert user2.verify_password(password), (
        "User2 should verify with the original password"
    )
    assert not user1.verify_password("wrongpassword"), (
        "User1 should not verify with wrong password"
    )
    assert not user2.verify_password("wrongpassword"), (
        "User2 should not verify with wrong password"
    )
