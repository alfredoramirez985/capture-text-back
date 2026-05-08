"""Domain entity: Item.

Pure Python dataclass — zero framework dependencies.
"""
from __future__ import annotations

import uuid
from dataclasses import dataclass, field
from datetime import datetime


@dataclass
class Item:
    title: str
    description: str | None = None
    is_active: bool = True
    id: uuid.UUID = field(default_factory=uuid.uuid4)
    created_at: datetime = field(default_factory=datetime.utcnow)
    updated_at: datetime = field(default_factory=datetime.utcnow)

    def deactivate(self) -> None:
        """Business rule: soft-delete the item."""
        self.is_active = False
        self.updated_at = datetime.utcnow()

    def update(self, title: str | None = None, description: str | None = None) -> None:
        """Business rule: update mutable fields."""
        if title is not None:
            self.title = title
        if description is not None:
            self.description = description
        self.updated_at = datetime.utcnow()
