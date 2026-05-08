"""Application Use Cases for Item.

Orchestrates domain entities and repository ports.
No framework-specific code belongs here.
"""
from __future__ import annotations

import uuid
from dataclasses import dataclass

from app.core.entities.item import Item
from app.core.ports.item_repository import ItemRepositoryPort


@dataclass
class CreateItemCommand:
    title: str
    description: str | None = None


@dataclass
class UpdateItemCommand:
    item_id: uuid.UUID
    title: str | None = None
    description: str | None = None


class ItemUseCases:
    def __init__(self, repository: ItemRepositoryPort) -> None:
        self._repo = repository

    async def get_item(self, item_id: uuid.UUID) -> Item:
        item = await self._repo.get_by_id(item_id)
        if item is None:
            raise ValueError(f"Item with id={item_id} not found.")
        return item

    async def list_items(self, skip: int = 0, limit: int = 100) -> list[Item]:
        return await self._repo.get_all(skip=skip, limit=limit)

    async def create_item(self, command: CreateItemCommand) -> Item:
        item = Item(title=command.title, description=command.description)
        return await self._repo.create(item)

    async def update_item(self, command: UpdateItemCommand) -> Item:
        item = await self.get_item(command.item_id)
        item.update(title=command.title, description=command.description)
        return await self._repo.update(item)

    async def delete_item(self, item_id: uuid.UUID) -> None:
        item = await self.get_item(item_id)
        item.deactivate()
        await self._repo.delete(item.id)
