"""Repository port (interface) for Item.

Defines the contract that any persistence implementation must satisfy.
"""
from __future__ import annotations

import uuid
from abc import ABC, abstractmethod

from app.core.entities.item import Item


class ItemRepositoryPort(ABC):
    @abstractmethod
    async def get_by_id(self, item_id: uuid.UUID) -> Item | None: ...

    @abstractmethod
    async def get_all(self, skip: int = 0, limit: int = 100) -> list[Item]: ...

    @abstractmethod
    async def create(self, item: Item) -> Item: ...

    @abstractmethod
    async def update(self, item: Item) -> Item: ...

    @abstractmethod
    async def delete(self, item_id: uuid.UUID) -> bool: ...
