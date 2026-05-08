"""SQLAlchemy implementation of ItemRepositoryPort."""
from __future__ import annotations

import uuid

from sqlalchemy import delete, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.entities.item import Item
from app.core.ports.item_repository import ItemRepositoryPort
from app.infrastructure.database.models import ItemModel


def _to_entity(model: ItemModel) -> Item:
    return Item(
        id=model.id,
        title=model.title,
        description=model.description,
        is_active=model.is_active,
        created_at=model.created_at,
        updated_at=model.updated_at,
    )


def _to_model(entity: Item) -> ItemModel:
    return ItemModel(
        id=entity.id,
        title=entity.title,
        description=entity.description,
        is_active=entity.is_active,
        created_at=entity.created_at,
        updated_at=entity.updated_at,
    )


class ItemRepositoryImpl(ItemRepositoryPort):
    def __init__(self, session: AsyncSession) -> None:
        self._session = session

    async def get_by_id(self, item_id: uuid.UUID) -> Item | None:
        result = await self._session.execute(
            select(ItemModel).where(ItemModel.id == item_id)
        )
        row = result.scalar_one_or_none()
        return _to_entity(row) if row else None

    async def get_all(self, skip: int = 0, limit: int = 100) -> list[Item]:
        result = await self._session.execute(
            select(ItemModel)
            .where(ItemModel.is_active == True)  # noqa: E712
            .offset(skip)
            .limit(limit)
            .order_by(ItemModel.created_at.desc())
        )
        return [_to_entity(row) for row in result.scalars().all()]

    async def create(self, item: Item) -> Item:
        model = _to_model(item)
        self._session.add(model)
        await self._session.flush()
        await self._session.refresh(model)
        return _to_entity(model)

    async def update(self, item: Item) -> Item:
        result = await self._session.execute(
            select(ItemModel).where(ItemModel.id == item.id)
        )
        model = result.scalar_one()
        model.title = item.title
        model.description = item.description
        model.is_active = item.is_active
        await self._session.flush()
        await self._session.refresh(model)
        return _to_entity(model)

    async def delete(self, item_id: uuid.UUID) -> bool:
        result = await self._session.execute(
            delete(ItemModel).where(ItemModel.id == item_id)
        )
        return result.rowcount > 0
