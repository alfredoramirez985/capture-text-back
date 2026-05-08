"""Repository port (interface) for User.

Defines the contract that any persistence implementation must satisfy.
"""
from __future__ import annotations

import uuid
from abc import ABC, abstractmethod

from app.core.entities.user import User


class UserRepositoryPort(ABC):
    @abstractmethod
    async def get_by_id(self, user_id: uuid.UUID) -> User | None: ...

    @abstractmethod
    async def get_by_email(self, email: str) -> User | None: ...

    @abstractmethod
    async def create(self, user: User) -> User: ...

    @abstractmethod
    async def exists_by_email(self, email: str) -> bool: ...
