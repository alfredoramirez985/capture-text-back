"""Password hashing service using bcrypt directly.

Uses the `bcrypt` package directly instead of passlib, which is incompatible
with bcrypt >= 4.0 on Python 3.11+.
"""
from __future__ import annotations

import bcrypt


class PasswordHasher:
    """Wraps the bcrypt library for hashing and verification."""

    def hash(self, plain: str) -> str:
        """Return the bcrypt hash of *plain*."""
        hashed = bcrypt.hashpw(plain.encode("utf-8"), bcrypt.gensalt())
        return hashed.decode("utf-8")

    def verify(self, plain: str, hashed: str) -> bool:
        """Return True if *plain* matches *hashed*."""
        return bcrypt.checkpw(plain.encode("utf-8"), hashed.encode("utf-8"))


# Singleton — safe to share across requests (stateless)
password_hasher = PasswordHasher()
