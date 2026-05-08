"""Unit tests for Item use cases using a mock repository."""
from __future__ import annotations

import uuid
from unittest.mock import AsyncMock

import pytest

from app.core.entities.item import Item
from app.use_cases.item_use_cases import CreateItemCommand, ItemUseCases, UpdateItemCommand


@pytest.fixture
def mock_repo():
    repo = AsyncMock()
    return repo


@pytest.fixture
def use_cases(mock_repo):
    return ItemUseCases(repository=mock_repo)


class TestItemUseCases:
    async def test_create_item(self, use_cases, mock_repo):
        item = Item(title="Hello", description="World")
        mock_repo.create.return_value = item
        result = await use_cases.create_item(CreateItemCommand(title="Hello", description="World"))
        assert result.title == "Hello"
        mock_repo.create.assert_called_once()

    async def test_get_item_not_found(self, use_cases, mock_repo):
        mock_repo.get_by_id.return_value = None
        with pytest.raises(ValueError, match="not found"):
            await use_cases.get_item(uuid.uuid4())

    async def test_delete_item(self, use_cases, mock_repo):
        item = Item(title="To Delete")
        mock_repo.get_by_id.return_value = item
        mock_repo.delete.return_value = True
        await use_cases.delete_item(item.id)
        mock_repo.delete.assert_called_once_with(item.id)
