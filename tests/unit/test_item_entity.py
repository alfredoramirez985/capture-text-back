"""Unit tests for Item domain entity."""
from __future__ import annotations

import uuid
from datetime import datetime

import pytest

from app.core.entities.item import Item


def make_item(**kwargs) -> Item:
    defaults = {"title": "Test Item", "description": "A test"}
    return Item(**{**defaults, **kwargs})


class TestItemEntity:
    def test_create_item_defaults(self):
        item = make_item()
        assert item.title == "Test Item"
        assert item.is_active is True
        assert isinstance(item.id, uuid.UUID)

    def test_deactivate(self):
        item = make_item()
        item.deactivate()
        assert item.is_active is False

    def test_update_title(self):
        item = make_item()
        original_updated = item.updated_at
        item.update(title="New Title")
        assert item.title == "New Title"

    def test_update_description(self):
        item = make_item()
        item.update(description="New desc")
        assert item.description == "New desc"

    def test_update_none_fields_ignored(self):
        item = make_item(title="Original")
        item.update(title=None)
        assert item.title == "Original"
