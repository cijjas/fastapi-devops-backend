from typing import Optional

import bcrypt
from pydantic import field_validator
from sqlmodel import Field, SQLModel

from settings.config import settings


class User(SQLModel, table=True):
    __tablename__ = "users"

    id: Optional[int] = Field(default=None, primary_key=True)
    username: str = Field(max_length=128, nullable=False)
    email: str = Field(max_length=128, nullable=False)
    active: bool = Field(default=True, nullable=False)
    password: str = Field(max_length=128, nullable=False)

    def verify_password(self, password: str) -> bool:
        """Verify if the provided password matches the stored hash."""
        return bcrypt.checkpw(password.encode("utf-8"), self.password.encode("utf-8"))

    def __init__(self, **data):
        if "password" in data:
            data["password"] = User._hash_password(data["password"])
        super().__init__(**data)

    @classmethod
    def _hash_password(cls, password: str) -> str:
        salt = bcrypt.gensalt()
        hashed_password = bcrypt.hashpw(password.encode("utf-8"), salt)
        return hashed_password.decode("utf-8")
