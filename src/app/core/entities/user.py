"""Domain entity: User.

Pure Python dataclass — zero framework dependencies.
"""
from __future__ import annotations

import uuid
from dataclasses import dataclass, field
from datetime import datetime


@dataclass
class User:
    full_name: str
    email: str
    hashed_password: str
    is_active: bool = True
    id: uuid.UUID = field(default_factory=uuid.uuid4)
    created_at: datetime = field(default_factory=datetime.utcnow)
    updated_at: datetime = field(default_factory=datetime.utcnow)

    def deactivate(self) -> None:
        """Business rule: soft-delete the user."""
        self.is_active = False
        self.updated_at = datetime.utcnow()
